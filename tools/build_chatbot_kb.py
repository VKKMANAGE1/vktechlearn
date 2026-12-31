#!/usr/bin/env python3
"""Build the VKTechLearn AI Assistant knowledge base (chatbot-kb.json).

Scans every public HTML page of the site (from sitemap.xml plus local HTML files
that are not in the sitemap), extracts the readable text, splits it into small
chunks and writes one compact JSON file. The Cloudflare Worker (ai-worker) loads
this file and retrieves the best chunks for each visitor question.

Run: python3 tools/build_chatbot_kb.py
"""
import glob
import hashlib
import html
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://vktechlearn.online"
OUT = os.path.join(ROOT, "chatbot-kb.json")

# Folders that are not part of the public site (apps, backups, build tools).
SKIP_PARTS = (
    "node_modules", ".git", "tools/", "deploy/", "backups/", "artifacts/", "tmp",
    "librechat", "shavi-ai/", "shavi-admin", "shavi-code", "shavi-media",
    "shavi-rag", "shavi-youtube", "shavi-ai-app", "openshorts", "bloom",
    "gridcraft", "deckcraft", "cadcraft", "pdfcraft", "wordcraft", "photocraft",
    "youtube/", "ai/static",
)
SKIP_NAME = re.compile(r"(test|tmp|backup|__|\.min\.)", re.I)

MAX_CHUNKS = 5
CHUNK_CHARS = 650
MIN_PAGE_CHARS = 120

BLOCK_TAGS = {
    "p", "div", "section", "article", "main", "li", "ul", "ol", "tr", "td", "th",
    "table", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "br", "hr",
    "header", "footer", "figure", "figcaption",
}
SKIP_TAGS = {"script", "style", "noscript", "svg", "canvas", "nav", "form", "button", "select", "option", "textarea", "iframe"}


class Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.skip_depth = 0
        self.title = ""
        self.in_title = False
        self.meta_desc = ""
        self.og_title = ""
        self.out = []

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attrs = dict(attrs)
        self.stack.append(tag)
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            name = (attrs.get("name") or attrs.get("property") or "").lower()
            content = (attrs.get("content") or "").strip()
            if name == "description" and content and not self.meta_desc:
                self.meta_desc = content
            if name == "og:title" and content and not self.og_title:
                self.og_title = content
        if tag in SKIP_TAGS:
            self.skip_depth += 1
        if tag in BLOCK_TAGS and not self.skip_depth:
            self.out.append("\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "title":
            self.in_title = False
        if tag in SKIP_TAGS and self.skip_depth:
            self.skip_depth -= 1
        if tag in BLOCK_TAGS and not self.skip_depth:
            self.out.append("\n")
        if self.stack:
            # pop until matching tag (tolerant to bad markup)
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        if self.skip_depth:
            return
        text = data.strip()
        if text:
            self.out.append(text + " ")


def clean_text(text):
    text = html.unescape(text)
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\s*\n\s*", "\n", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def extract_page(path):
    try:
        raw = open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return None
    if len(raw) < 200:
        return None
    parser = Extractor()
    try:
        parser.feed(raw)
    except Exception:
        pass
    lines = [ln.strip() for ln in clean_text("".join(parser.out)).split("\n") if len(ln.strip()) > 1]
    # drop short repeated nav/menu noise lines
    lines = [ln for ln in lines if len(ln) >= 12 or ln.endswith((".", "?", "!", ":"))]
    text = "\n".join(lines)
    title = clean_text(parser.title or parser.og_title or "")
    if not title:
        m = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.S | re.I)
        if m:
            title = clean_text(re.sub(r"<[^>]+>", " ", m.group(1)))
    return {
        "title": title[:160],
        "desc": clean_text(parser.meta_desc)[:220],
        "text": text,
    }


def chunk_text(text, limit=CHUNK_CHARS):
    sentences = []
    for line in text.split("\n"):
        for part in re.split(r"(?<=[.!?।])\s+", line):
            part = part.strip()
            if part:
                sentences.append(part)
    chunks, buf = [], ""
    for sentence in sentences:
        if len(sentence) > limit:
            sentence = sentence[:limit]
        if buf and len(buf) + 1 + len(sentence) > limit:
            chunks.append(buf.strip())
            buf = sentence
        else:
            buf = (buf + " " + sentence).strip()
    if buf:
        chunks.append(buf.strip())
    return chunks


def sitemap_paths():
    paths = []
    sm = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(sm):
        xml = open(sm, encoding="utf-8").read()
        for loc in re.findall(r"<loc>\s*(.*?)\s*</loc>", xml):
            loc = loc.strip()
            if loc.startswith(SITE):
                loc = loc[len(SITE):]
            if loc.startswith("/"):
                paths.append(loc)
    return paths


def url_for_file(rel):
    rel = rel.replace(os.sep, "/")
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    if rel == "index.html":
        return "/"
    return "/" + rel


def file_for_url(path):
    rel = path.lstrip("/")
    if not rel or rel.endswith("/"):
        return os.path.join(ROOT, rel, "index.html")
    if rel.endswith(".html"):
        return os.path.join(ROOT, rel)
    return os.path.join(ROOT, rel, "index.html")


def is_public_file(rel):
    rel = rel.replace(os.sep, "/")
    if any(part in rel for part in SKIP_PARTS):
        return False
    if SKIP_NAME.search(os.path.basename(rel)):
        return False
    return True


def main():
    url_files = {}
    for path in sitemap_paths():
        f = file_for_url(path)
        if os.path.isfile(f):
            url_files[url_for_file(os.path.relpath(f, ROOT))] = f
    for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        rel = os.path.relpath(f, ROOT)
        if not is_public_file(rel):
            continue
        url_files.setdefault(url_for_file(rel), f)

    pages = []
    seen_hash = set()
    for url in sorted(url_files):
        info = extract_page(url_files[url])
        if not info:
            continue
        text = info["text"]
        if len(text) < MIN_PAGE_CHARS:
            continue
        chunks = chunk_text(text)[:MAX_CHUNKS]
        if not chunks:
            continue
        digest = hashlib.sha1((" ".join(chunks)).encode("utf-8", "ignore")).hexdigest()
        if digest in seen_hash:
            continue
        seen_hash.add(digest)
        pages.append({"u": url, "t": info["title"], "d": info["desc"], "c": chunks})

    # The homepage is rendered by JavaScript (posts, tools), so its static text is thin.
    # Add a short, factual overview built from the About page and the toolkit index.
    by_url = {p["u"]: p for p in pages}
    home = by_url.get("/")
    about = by_url.get("/about.html") or {}
    toolkit = by_url.get("/toolkit/") or {}
    overview_bits = []
    if about.get("d"):
        overview_bits.append(about["d"])
    if about.get("c"):
        overview_bits.append(about["c"][0])
    if toolkit.get("c"):
        overview_bits.append("Free tools on VKTechLearn: " + toolkit["c"][0][:500])
    post_titles = [p["t"].split(" — ")[0] for p in pages if p["u"].startswith("/posts/")][:40]
    if post_titles:
        overview_bits.append("Recent articles on VKTechLearn include: " + "; ".join(post_titles))
    if overview_bits:
        extra = "\n".join(overview_bits)
        if home:
            home["c"] = chunk_text(extra)[:MAX_CHUNKS]
        else:
            pages.append({"u": "/", "t": "VK Tech Learn — Tech News, Computer Guides & Free Tools", "d": "", "c": chunk_text(extra)[:MAX_CHUNKS]})

    data = {"v": 1, "site": SITE, "count": len(pages), "pages": pages}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    size = os.path.getsize(OUT)
    chunks_total = sum(len(p["c"]) for p in pages)
    print(f"chatbot-kb.json: {len(pages)} pages, {chunks_total} chunks, {size/1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
