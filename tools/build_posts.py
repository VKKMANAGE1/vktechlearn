#!/usr/bin/env python3
"""Build static post pages for vktechlearn from the public Blogger JSON feed.

Usage:
    python3 tools/build_posts.py [feed.json] [--out posts]

It writes one HTML file per Blogger post into posts/ plus the shared post.css,
and prints a JSON map of original post URL -> local page (also saved to
/tmp/vk-slugmap.json) so the homepage cards can be pointed at local pages.
"""
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adsense  # noqa: E402  (site-wide ads.txt loader)
import analytics  # noqa: E402  (GA4 page views per post/tool)
import post_seo  # noqa: E402  (shared SEO head + hero images)
import share  # noqa: E402  (WhatsApp/Facebook/X/Telegram/LinkedIn share bars)

FEED_URL = os.environ.get("FEED_URL", "https://www.blogger.com/feeds/994118461602418597/posts/default?alt=json&max-results=500")
SITE_URL = os.environ.get("SITE_URL", "https://vktechlearn.online").rstrip("/")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR = "Vïnâý Kúshwâhå"
OUT_DIR = os.path.join(ROOT, "posts")
CSS_PATH = os.path.join(ROOT, "post.css")

POST_CSS = """/* VK Tech Learn - single post page */
:root {
  --bg: #05070d;
  --panel: #0b1020;
  --panel-2: #0e1526;
  --line: rgba(0, 229, 255, .22);
  --cyan: #00e5ff;
  --pink: #ff2d95;
  --text: #dbe6f5;
  --muted: #8ea0b8;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background:
    radial-gradient(900px 500px at 15% -10%, rgba(0, 229, 255, .14), transparent 60%),
    radial-gradient(700px 420px at 90% 0%, rgba(255, 45, 149, .12), transparent 60%),
    var(--bg);
  color: var(--text);
  font-family: "Inter", "Mukta", "Noto Sans Devanagari", "Segoe UI", system-ui, -apple-system, sans-serif;
  font-size: 17.5px;
  line-height: 1.85;
  min-height: 100vh;
}
a { color: var(--cyan); }
a:hover { color: #7cf3ff; }
.wrap { width: min(860px, 100% - 2rem); margin: 0 auto; }
header.post-head {
  position: sticky; top: 0; z-index: 5;
  backdrop-filter: blur(14px);
  background: rgba(5, 7, 13, .82);
  border-bottom: 1px solid var(--line);
}
.post-head .wrap {
  display: flex; align-items: center; justify-content: space-between;
  gap: 1rem; padding: .8rem 0;
}
.brand {
  font-family: "Orbitron", "Rajdhani", sans-serif;
  font-weight: 700; letter-spacing: .12em; text-decoration: none;
  font-size: .95rem; color: #fff;
  text-shadow: 0 0 14px rgba(0, 229, 255, .55);
}
.brand span { color: var(--cyan); }
.back {
  font-size: .82rem; text-decoration: none; color: var(--muted);
  border: 1px solid var(--line); border-radius: 999px; padding: .3rem .8rem;
  white-space: nowrap;
}
.back:hover { color: var(--cyan); border-color: var(--cyan); }
main.post { padding: 2.2rem 0 3rem; }
.meta {
  display: flex; flex-wrap: wrap; align-items: center; gap: .7rem;
  font-size: .78rem; letter-spacing: .14em; text-transform: uppercase;
  color: var(--muted); margin-bottom: .9rem;
}
.tag {
  color: var(--pink); border: 1px solid rgba(255, 45, 149, .4);
  border-radius: 6px; padding: .12rem .5rem;
}
h1.post-title {
  font-family: "Sora", "Mukta", sans-serif;
  font-size: clamp(1.5rem, 4vw, 2.3rem);
  line-height: 1.3; margin: 0 0 1.1rem; color: #f4f8ff;
}
.hero-img {
  width: 100%; border-radius: 14px; margin: 0 0 1.6rem;
  border: 1px solid var(--line); display: block;
}
.post-body {
  background: linear-gradient(180deg, rgba(11, 16, 32, .92), rgba(8, 12, 24, .92));
  border: 1px solid var(--line); border-radius: 16px;
  padding: clamp(1.1rem, 3vw, 2rem);
  box-shadow: 0 0 40px rgba(0, 229, 255, .07);
  overflow-wrap: anywhere;
}
.post-body h1, .post-body h2, .post-body h3, .post-body h4 {
  font-family: "Sora", "Mukta", sans-serif;
  color: #eaf7ff; line-height: 1.35; margin: 1.7rem 0 .6rem;
}
.post-body h1 { font-size: 1.32rem; }
.post-body h2 { font-size: 1.28rem; }
.post-body h3 { font-size: 1.1rem; }
.post-body p {
  margin: .85rem 0;
  text-align: justify;
  text-justify: inter-word;
}
.post-body ul, .post-body ol { padding-left: 1.4rem; margin: .9rem 0; }
.post-body li { margin: .35rem 0; text-align: justify; }
.post-body img { max-width: 100%; height: auto; border-radius: 10px; display: block; margin: 1rem auto; }
.post-hero { margin: 1.2rem 0 1.6rem; }
.post-hero img { max-width: 100%; height: auto; border-radius: 12px; display: block; margin: 0 auto; }
.post-hero figcaption { color: var(--muted); font-size: .82rem; text-align: center; margin-top: .5rem; }
.post-body a { text-decoration: underline; text-underline-offset: 2px; }
.post-body blockquote {
  margin: 1.2rem 0; padding: .6rem 1rem; border-left: 3px solid var(--cyan);
  background: rgba(0, 229, 255, .06); color: #cfe6f5; border-radius: 0 10px 10px 0;
}
.post-body code {
  background: rgba(0, 229, 255, .1); padding: .1rem .35rem; border-radius: 5px;
  font-size: .92em;
}
.post-body pre {
  background: #050a14; border: 1px solid var(--line); border-radius: 10px;
  padding: 1rem; overflow-x: auto;
}
.post-body table { width: 100%; display: block; overflow-x: auto; border-collapse: collapse; margin: 1rem 0; }
.post-body th, .post-body td { border: 1px solid var(--line); padding: .5rem .7rem; text-align: left; }
.post-body iframe { width: 100%; aspect-ratio: 16 / 9; height: auto; border: 0; border-radius: 12px; margin: 1rem 0; }
.post-foot { margin-top: 1.6rem; display: flex; flex-wrap: wrap; gap: .8rem; }
.post-foot a {
  text-decoration: none; border: 1px solid var(--line); border-radius: 999px;
  padding: .5rem 1rem; font-size: .85rem; color: var(--text);
}
.post-foot a:hover { border-color: var(--cyan); color: var(--cyan); }
footer.site-foot {
  border-top: 1px solid var(--line); padding: 1.4rem 0 2.2rem;
  font-size: .8rem; color: var(--muted); text-align: center;
}
.free-tools {
  margin: 1.7rem 0; padding: .95rem 1.05rem;
  background: rgba(0, 229, 255, .05);
  border: 1px solid rgba(0, 229, 255, .28);
  border-left: 3px solid var(--cyan);
  border-radius: 12px;
}
.free-tools .ft-title {
  margin: 0 0 .55rem; font-family: Sora, Mukta, sans-serif;
  font-size: .95rem; font-weight: 600; color: var(--text) !important;
  text-align: left;
}
.free-tools ul { margin: 0; padding-left: 1.1rem; }
.free-tools li { margin: .3rem 0; font-size: .92rem; line-height: 1.7; text-align: left; }
.free-tools a { color: var(--cyan); text-decoration: none; font-weight: 600; }
.free-tools a:hover { text-decoration: underline; }
.free-tools .ft-note {
  margin: .6rem 0 0; font-size: .78rem; line-height: 1.6;
  color: var(--muted) !important; text-align: left;
}
.share-bar {
  display: flex; flex-wrap: wrap; align-items: center; gap: .45rem;
  margin: 1rem 0 1.2rem;
}
.share-bar .share-label {
  font-size: .74rem; letter-spacing: .12em; text-transform: uppercase;
  color: var(--muted); margin-right: .25rem;
}
.share-btn {
  display: inline-flex; align-items: center; justify-content: center;
  width: 2.4rem; height: 2.4rem; padding: 0;
  border: 1px solid var(--line); border-radius: 999px;
  background: rgba(11, 16, 32, .72); color: var(--text);
  cursor: pointer; text-decoration: none;
  transition: transform .15s ease, border-color .15s ease, color .15s ease;
}
.share-btn svg { width: 1.15rem; height: 1.15rem; fill: currentColor; display: block; }
.share-btn.share-copy svg { fill: none; }
.share-btn:hover { transform: translateY(-2px); border-color: var(--cyan); color: var(--cyan); }
.share-wa:hover { color: #25d366; border-color: #25d366; }
.share-fb:hover { color: #1877f2; border-color: #1877f2; }
.share-x:hover { color: #ffffff; border-color: #ffffff; }
.share-tg:hover { color: #2aabee; border-color: #2aabee; }
.share-li:hover { color: #0a66c2; border-color: #0a66c2; }
.share-btn.copied { color: #b6ff2e; border-color: #b6ff2e; }
@media (max-width: 520px) {
  body { font-size: 16px; }
  .post-head .wrap { padding: .65rem 0; }
  .free-tools { padding: .85rem .9rem; }
  .share-bar .share-label { width: 100%; margin: 0 0 .1rem; }
  .share-btn { width: 2.7rem; height: 2.7rem; }
}
"""

PAGE = """<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — VK Tech Learn</title>
<meta name="description" content="{description}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<link rel="canonical" href="{canonical}">
{alt_en}
{seo_html}
<link rel="icon" type="image/png" href="../img/favicon.png">
<link rel="apple-touch-icon" href="../img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Mukta:wght@400;500;600;700&family=Sora:wght@600;700&family=Orbitron:wght@700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../post.min.css?v=2">
<link rel="stylesheet" href="../theme.css">
<script src="../theme.js"></script>
{adsense}
{analytics}
<link rel="stylesheet" href="/particles-bg.css">
</head>
<body>
<div id="particles-js" aria-hidden="true"></div>
<header class="post-head">
  <div class="wrap">
    <a class="brand" href="../index.html"><img class="brand-mark" src="../img/logo.png" alt="" width="116" height="40" aria-hidden="true" decoding="async" /><span class="brand-name brand-glitch" data-text="VK TECH LEARN">VK <span>TECH</span> LEARN</span></a>
    {post_actions}
  </div>
</header>
<main class="post">
  <div class="wrap">
    <div class="meta">
      {label_html}
      <time datetime="{iso}">{date}</time>
      <span class="author" style="color: var(--muted); font-size: .78rem;">by <a href="/profile.html">{author}</a></span>
    </div>
    <h1 class="post-title">{title}</h1>
    {hero_html}
    {share_top}
    <article class="post-body">
{body}
    </article>
    {share_bottom}
    <div class="post-foot">
      <a href="../index.html#latest">&larr; Back to all posts</a>
    </div>
  </div>
</main>
<footer class="site-foot">
  <div class="wrap">&copy; {year} VK Tech Learn &middot; All rights reserved &middot; <a href="../index.html">vktechlearn</a></div>
</footer>
<script src="../visits.js" defer></script>
<script>
  (function () {{
    try {{
      var m = /[/]posts[/]([a-z0-9-]+)[.]html$/i.exec(location.pathname);
      if (!m) return;
      var slug = m[1];
      var key = "vk-post-views";
      var seen = "vk-viewed:" + slug;
      if (sessionStorage.getItem(seen)) return;
      var map = JSON.parse(localStorage.getItem(key) || "{{}}");
      map[slug] = (map[slug] || 0) + 1;
      localStorage.setItem(key, JSON.stringify(map));
      sessionStorage.setItem(seen, "1");
      fetch("https://vktechlearn-views-api-ptsde1-preview.freebuff.site/api/view", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ slug: slug }}),
        keepalive: true
      }}).catch(function () {{}});
    }} catch (e) {{}}
  }})();
</script>
<script src="/particles-bg.js" defer></script>
</body>
</html>
"""


EN_DIR = os.path.join(ROOT, "posts", "en")
BACK = '<a class="back" href="../index.html#latest">&larr; All posts</a>'


def en_path(slug):
    return os.path.join(EN_DIR, f"{slug}.html")


def has_english(slug):
    return os.path.isfile(en_path(slug))


def post_actions(slug):
    """Header actions: the language switch appears once an English page exists."""
    link = (
        f'<a class="lang-switch" href="en/{slug}.html" hreflang="en" lang="en">Read in English</a>'
    )
    if has_english(slug):
        return f'<div class="post-actions">\n      {link}\n      {BACK}\n    </div>'
    return BACK


def alt_en(slug):
    if not has_english(slug):
        return ""
    return f'<link rel="alternate" hreflang="en" href="{SITE_URL}/posts/en/{slug}.html">'


PAGE_EN = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — VK Tech Learn</title>
<meta name="description" content="{description}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="en_IN">
<link rel="canonical" href="{canonical}">
{alt_hi}
{seo_html}
<link rel="icon" type="image/png" href="../../img/favicon.png">
<link rel="apple-touch-icon" href="../../img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Mukta:wght@400;500;600;700&family=Sora:wght@600;700&family=Orbitron:wght@700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../post.min.css?v=2">
<link rel="stylesheet" href="../../theme.css">
<script src="../../theme.js"></script>
{adsense}
{analytics}
<link rel="stylesheet" href="/particles-bg.css">
</head>
<body>
<div id="particles-js" aria-hidden="true"></div>
<header class="post-head">
  <div class="wrap">
    <a class="brand" href="../../index.html"><img class="brand-mark" src="../../img/logo.png" alt="" width="116" height="40" aria-hidden="true" decoding="async" /><span class="brand-name brand-glitch" data-text="VK TECH LEARN">VK <span>TECH</span> LEARN</span></a>
    <div class="post-actions">
      <a class="lang-switch" href="../{slug}.html" hreflang="hi" lang="hi">हिंदी में पढ़ें</a>
      <a class="back" href="../../index.html#latest">&larr; All posts</a>
    </div>
  </div>
</header>
<main class="post">
  <div class="wrap">
    <div class="meta">
      {label_html}
      <time datetime="{iso}">{date}</time>
      <span class="author" style="color: var(--muted); font-size: .78rem;">by <a href="/profile.html">{author}</a></span>
    </div>
    <h1 class="post-title">{title}</h1>
    {hero_html}
    {share_top}
    <article class="post-body">
{body}
    </article>
    {share_bottom}
    <div class="post-foot">
      <a href="../../index.html#latest">&larr; Back to all posts</a>
    </div>
  </div>
</main>
<footer class="site-foot">
  <div class="wrap">&copy; {year} VK Tech Learn &middot; All rights reserved &middot; <a href="../../index.html">vktechlearn</a></div>
</footer>
<script src="../../visits.js" defer></script>
<script src="/particles-bg.js" defer></script>
</body>
</html>
"""


FLAGS_PATH = os.path.join(ROOT, "tools", "content_flags.json")
COVERS_PATH = os.path.join(ROOT, "tools", "cover_specs.json")
LOCAL_SRC = os.path.join(ROOT, "tools", "local_posts")

# Text fixes for feed posts whose Blogger copy carries an editing artifact.
# Applied to the title and body before the page is rendered.
TEXT_FIXES = {
    "wi-fi-speed": (("MERE NIYAMO PAR ", ""), ("MERE NIYAMO PAR", "")),
}


def fix_known_leaks(text, slug):
    for old, new in TEXT_FIXES.get(slug, ()):
        text = text.replace(old, new)
    return text


def _read_json(path, default):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def audit_noindex():
    return set(_read_json(FLAGS_PATH, {}).get("noindex", []))


def audit_retired():
    """Slugs pulled from the site (low-value news rewrites). Their Blogger originals
    stay online, but no page is generated for them here."""
    return set(_read_json(FLAGS_PATH, {}).get("retired", []))


def strip_retired_links(page):
    """Unwrap links that point at a retired page, so no page ships a 404 link."""
    for slug in audit_retired():
        page = re.sub(
            r'<a\b[^>]*href="/?[^"]*/posts/' + re.escape(slug) + r'\.html"[^>]*>(.*?)</a>',
            r"\1",
            page,
            flags=re.S | re.I,
        )
    return page


def audit_covers():
    return {item["slug"]: item for item in _read_json(COVERS_PATH, [])}


def _swap_cover(page, spec):
    """Replace images pulled from other sites with the local branded cover."""
    title = re.sub(r"\s+", " ", html.unescape(spec.get("title") or spec["slug"])).strip()
    figure = (
        "<figure>\n"
        f'<img src="../img/posts/{spec["slug"]}-cover.jpg" alt="{html.escape(title[:110])}" '
        'width="1392" height="752" loading="lazy" decoding="async">\n'
        f"<figcaption>{html.escape(title[:120])} — VK Tech Learn cover</figcaption>\n"
        "</figure>"
    )
    page = re.sub(
        r"[ \t]*<figure[^>]*>(?:(?!</figure>).)*?src=\"https?://(?:(?!</figure>).)*?</figure>\s*",
        "",
        page,
        flags=re.S | re.I,
    )
    page = re.sub(r"<a[^>]*>\s*<img[^>]+src=\"https?://[^\"]+\"[^>]*>\s*</a>", "", page, flags=re.I)
    page = re.sub(r"<img[^>]+src=\"https?://[^\"]+\"[^>]*>", "", page, flags=re.I)
    start = page.find('<article class="post-body">')
    if start == -1:
        return page
    pos = page.find("</p>", start)
    if pos == -1:
        pos = page.find("</article>", start)
        if pos == -1:
            return page
        return page[:pos] + figure + "\n    " + page[pos:]
    pos += len("</p>")
    return page[:pos] + "\n\n    " + figure + page[pos:]


def _localize_jsonld(page, local):
    """Rewrite every image URL inside the article JSON-LD to the local cover."""
    def walk(node):
        if isinstance(node, dict):
            if node.get("@type") == "ImageObject" and str(node.get("url", "")).startswith("http"):
                node["url"] = local
            if str(node.get("thumbnailUrl", "")).startswith("http"):
                node["thumbnailUrl"] = local
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    def replace(match):
        try:
            data = json.loads(match.group(1))
        except ValueError:
            return match.group(0)
        walk(data)
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>"

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', replace, page, flags=re.S)


def localize_og(page, slug):
    """Point social/JSON-LD images at the local branded cover, not the source site."""
    if not os.path.exists(os.path.join(ROOT, "img", "posts", f"{slug}-cover.jpg")):
        return page
    local = f"https://vktechlearn.online/img/posts/{slug}-cover.jpg"
    match = re.search(r'property="og:image" content="([^"]*)"', page)
    if not match or match.group(1) == local:
        return _localize_jsonld(page, local)
    head, sep, tail = page.partition("</head>")
    if match.group(1) not in head:
        return _localize_jsonld(page, local)
    return _localize_jsonld(head.replace(match.group(1), local) + sep + tail, local)


def apply_audit_flags(posts_dir=None):
    """Add noindex to thin posts and swap hotlinked photos for local covers."""
    posts_dir = posts_dir or OUT_DIR
    noindex = audit_noindex()
    covers = audit_covers()
    changed = 0
    for name in sorted(os.listdir(posts_dir)):
        if not name.endswith(".html"):
            continue
        slug = name[:-5]
        path = os.path.join(posts_dir, name)
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        original = page
        if slug in noindex:
            if 'name="robots"' in page:
                page = re.sub(
                    r'<meta name="robots" content="[^"]*">',
                    '<meta name="robots" content="noindex, follow">',
                    page,
                    count=1,
                )
            else:
                page = page.replace(
                    '<meta name="description"',
                    '<meta name="robots" content="noindex, follow">\n<meta name="description"',
                    1,
                )
        page = localize_og(page, slug)
        spec = covers.get(slug)
        if spec and "-cover.jpg" not in page:
            page = _swap_cover(page, spec)
        if page != original:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(page)
            changed += 1
    return changed


def fetch_feed(path):
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    with urllib.request.urlopen(FEED_URL, timeout=60) as response:
        return json.load(response)


def strip_duplicate_title_heading(body, title):
    """Drop a leading heading that just repeats the page title."""
    def norm(value):
        text = re.sub(r"<[^>]+>", " ", value)
        text = re.sub(r"\s+", " ", html.unescape(text)).strip().lower()
        return text.strip(" ?!:.-\u0964")

    heading = re.match(r"\s*<h([1-3])\b[^>]*>(.*?)</h\1>", body, flags=re.S | re.I)
    if heading and norm(heading.group(2)) == norm(title):
        return body[heading.end():].lstrip()
    return body


def normalize_images(body, title):
    """Give every image a descriptive alt and lazy loading."""
    alt_text = re.sub(r"<[^>]+>", " ", title)
    alt_text = re.sub(r"\s+", " ", html.unescape(alt_text)).strip() or "VK Tech Learn"
    if len(alt_text) > 95:
        alt_text = alt_text[:92].rstrip(" ,.-") + "..."

    def repl(match):
        tag = match.group(0)
        def fix_alt(match):
            value = match.group(2).strip()
            if (not value or value.lower().startswith("http") or len(value) < 4
                    or re.search(r"\.(?:png|jpe?g|webp|gif|svg)\b", value, re.I)
                    or (" " not in value and value.count("-") >= 2)):
                return f' alt="{html.escape(alt_text)}"'
            return match.group(0)

        if re.search(r"\salt\s*=", tag, re.I):
            tag = re.sub(r"\salt\s*=\s*([\"'])(.*?)\1", fix_alt, tag, flags=re.I)
        else:
            tag = tag[:-1].rstrip("/").rstrip() + f' alt="{html.escape(alt_text)}">'
        if "loading=" not in tag.lower():
            tag = tag[:-1].rstrip("/").rstrip() + ' loading="lazy" decoding="async">'
        return tag

    return re.sub(r"<img\b[^>]*>", repl, body, flags=re.I)


SITE_PAGE_LINKS = {
    "/p/contact-us.html": "/contact.html",
    "/p/about-us.html": "/about.html",
    "/p/privacy-policy.html": "/privacy-policy.html",
    "/p/terms-conditions.html": "/terms-conditions.html",
    "/p/dmca-disclaimer.html": "/dmca-disclaimer.html",
    "/p/ai.html": "/#tools",
    "/feeds/posts/default": "/feed.xml",
}

PLACEHOLDER_IMG = re.compile(
    r'<img\b[^>]*src="(?:IMAGE_URL_HERE|[^"]*screenshot\d+\.png|/mnt/data/[^"]*)"[^>]*>',
    re.I,
)


def fix_site_links(body):
    """Point old Blogger pages at the local pages the site serves now."""
    for old, new in SITE_PAGE_LINKS.items():
        body = re.sub(
            r'href="https?://(?:www\.)?vktechlearn\.(?:site|online)' + re.escape(old) + r'"',
            'href="' + new + '"',
            body,
            flags=re.I,
        )
    return body


def drop_placeholder_images(body):
    """Remove images whose source is a placeholder or a local path from a paste."""
    return PLACEHOLDER_IMG.sub("", body)


def strip_pasted_ui(body):
    """Drop pasted chat-app markup (image galleries, buttons, icons)."""
    out, i = [], 0
    opener = '<span class="contents">'
    while True:
        start = body.find(opener, i)
        if start < 0:
            out.append(body[i:])
            break
        out.append(body[i:start])
        depth, cursor, end = 1, start + len(opener), len(body)
        while True:
            match = re.search(r"<span\b|</span>", body[cursor:])
            if not match:
                break
            if match.group(0) == "</span>":
                depth -= 1
                if depth == 0:
                    end = cursor + match.end()
                    break
            else:
                depth += 1
            cursor += match.end()
        block = body[start:end]
        if not re.search(r"<(?:div|button|svg|table)\b", block):
            out.append(block)
        i = end
    return "".join(out)


def clean_content(raw, url_to_slug, title=""):
    body = raw or ""
    body = re.sub(r"<!doctype[^>]*>", "", body, flags=re.I)
    head_match = re.search(r"<head\b[^>]*>(.*?)</head\b>", body, flags=re.S | re.I)
    if head_match:
        body = body[head_match.end():]
    body_match = re.search(r"<body\b[^>]*>(.*?)</body\b>", body, flags=re.S | re.I)
    if body_match:
        body = body_match.group(1)
    body = re.sub(r"</?(?:html|body|head)\b[^>]*>", "", body, flags=re.I)
    body = re.sub(r"<meta\b[^>]*>", "", body, flags=re.I)
    body = re.sub(r"<link\b[^>]*>", "", body, flags=re.I)
    body = re.sub(r"<title\b[^>]*>.*?</title>", "", body, flags=re.S | re.I)
    body = re.sub(r"<script\b[^>]*>.*?</script>", "", body, flags=re.S | re.I)
    body = re.sub(r"<style\b[^>]*>.*?</style>", "", body, flags=re.S | re.I)
    body = re.sub(r"\s+on[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*')", "", body, flags=re.I)
    body = re.sub(r"\sstyle\s*=\s*(\"[^\"]*\"|'[^']*')", "", body, flags=re.I)
    body = re.sub(r"\sdata-[a-z0-9-]+\s*=\s*(\"[^\"]*\"|'[^']*')", "", body, flags=re.I)
    body = re.sub(r"\s(?:width|height)\s*=\s*\"\d+\"", "", body, flags=re.I)

    def normalize(value):
        return re.sub(r"^https?://(?:www\.)?", "", value.split("?")[0].split("#")[0], flags=re.I)

    normalized_map = {normalize(key): value for key, value in url_to_slug.items()}

    def local_link(match):
        target = match.group(1)
        return normalized_map.get(normalize(target), target)

    for pattern in (
        r"href=\"(https?://(?:www\.)?vktechlearn\.(?:site|online)/\d{4}/\d{2}/[^\"]+\.html)\"",
        r"href=\"(https?://(?:www\.)?vktechlearn\.(?:site|online)/\d{4}/\d{2}/[^\"]+\.html)\?[^\"]*\"",
    ):
        body = re.sub(pattern, lambda m: 'href="' + local_link(m) + '"', body)
    body = re.sub(r"https?://(?:www\.)?vktechlearn\.(?:site|online)", "https://vktechlearn.online", body, flags=re.I)
    body = re.sub(r"<p>(?:&nbsp;|\s)*</p>\s*", "", body, count=1, flags=re.I)
    body = unwrap_paragraph_headings(body)
    body = re.sub(r"(</(?:h[1-4]|p|li|ul|ol|div|table|tr|td|blockquote)>)[>]+", r"\1", body, flags=re.I)
    body = re.sub(r"<h1\b", "<h2", body, flags=re.I)
    body = re.sub(r"</h1\b", "</h2", body, flags=re.I)
    body = fix_site_links(body)
    body = strip_pasted_ui(body)
    body = drop_placeholder_images(body)
    body = normalize_images(body, title)
    return body.strip()


BLOCK_TAGS = r"(?:p|ul|ol|div|table|figure|blockquote|pre|img|iframe)"


def unwrap_paragraph_headings(body):
    """Some Blogger posts wrap whole paragraphs in <h2>/<h3> tags; keep only real headings."""
    block = re.compile(r"<" + BLOCK_TAGS + r"\b", re.I)

    def plain_text(fragment):
        text = re.sub(r"<[^>]+>", " ", fragment)
        return re.sub(r"\s+", " ", html.unescape(text)).strip()

    def repl(match):
        level, attrs, inner = match.group(1), match.group(2), match.group(3).strip()
        if not inner:
            return ""
        if not block.search(inner):
            return f"<h{level}{attrs}>{inner}</h{level}>"
        # Heading tag wraps real content: keep a short leading line as heading, unwrap the rest.
        head = ""
        rest = inner
        lead = re.match(r"^(.*?)(?=<" + BLOCK_TAGS + r"\b)", inner, re.S | re.I)
        if lead and lead.group(1).strip():
            head_html = lead.group(1).strip()
            if 0 < len(plain_text(head_html)) <= 70:
                head = f"<h{level}{attrs}>{head_html}</h{level}>"
                rest = inner[len(lead.group(1)):]
        return head + rest

    return re.sub(r"<h([1-4])\b([^>]*)>(.*?)</h\1>", repl, body, flags=re.S | re.I)


def local_cover(slug):
    """Repo-owned card image, so the homepage never hotlinks another site's photo."""
    for name in (f"{slug}-cover.jpg", f"{slug}.jpg", f"{slug}-hero-hindi.jpg"):
        rel = f"img/posts/{name}"
        if os.path.isfile(os.path.join(ROOT, rel)):
            return rel
    return ""


def summary_for(post, body):
    text = re.sub(r"<[^>]+>", " ", body)
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    if len(text) > 150:
        text = text[:150].rstrip() + "\u2026"
    image = local_cover(post["slug"]) or post["image"] or ""
    if image.startswith("http://"):
        image = "https://" + image[len("http://"):]
    return {
        "title": post["title"],
        "url": f"posts/{post['slug']}.html",
        "date": post["published"][:10],
        "labels": post["labels"],
        "image": image,
        "excerpt": text,
    }


def update_index(posts):
    index_path = os.path.join(ROOT, "index.html")
    page = open(index_path, encoding="utf-8").read()
    start = page.index("const POSTS = [")
    end = page.index(";\n    const ALL_TOOLS =", start)
    block = "const POSTS = " + json.dumps(posts, ensure_ascii=False, separators=(",", ":"))
    page = page[:start] + block + page[end:]
    with open(index_path, "w", encoding="utf-8") as handle:
        handle.write(page)
    return len(posts)


TOOLS_HEADING_RELEVANT = "🛠️ इस पोस्ट से जुड़े फ्री टूल्स"
TOOLS_HEADING_DEFAULT = "🛠️ काम आने वाले फ्री टूल्स"
TOOLS_NOTE = (
    "सारे टूल्स आपके ब्राउज़र में ही चलते हैं — फाइल सर्वर पर अपलोड नहीं होती, "
    "इंस्टॉल या लॉगिन की ज़रूरत नहीं।"
)
TOOL_ORDER = ["pdfcraft", "photocraft", "wordcraft", "gridcraft", "deckcraft", "cadcraft"]
TOOL_INFO = {
    "pdfcraft": {
        "name": "PdfCraft",
        "path": "/pdfcraft/",
        "desc": "PDF मर्ज, कंप्रेस, साइन और एडिट — सीधे ब्राउज़र में।",
        "tokens": {
            "pdf", "pdfs", "merge", "compress", "compression", "split", "sign",
            "signature", "scan", "scanner", "form", "forms", "print", "ebook", "adobe",
        },
        "phrases": ("portable document",),
        "hub": ("/pdf/", "20+ अलग PDF टूल्स — मर्ज, स्प्लिट, OCR, JPG↔PDF, साइन"),
    },
    "photocraft": {
        "name": "PhotoCraft",
        "path": "/photocraft/",
        "desc": "फोटो क्रॉप, रीटच, बैकग्राउंड और एक्सपोर्ट — ब्राउज़र में।",
        "tokens": {
            "photo", "photos", "image", "images", "pic", "pics", "picture", "pictures",
            "wallpaper", "thumbnail", "thumbnails", "graphic", "graphics", "screenshot",
            "screenshots", "camera", "cover", "poster",
        },
        "phrases": ("photo editing", "image editing"),
    },
    "wordcraft": {
        "name": "WordCraft",
        "path": "/wordcraft/",
        "desc": "डॉक्यूमेंट लिखें, फॉर्मेट करें और PDF/DOCX में सेव करें।",
        "tokens": {
            "word", "words", "document", "documents", "docs", "resume", "cv", "typing",
            "letter", "notes", "writing", "writer", "blog", "blogger", "proofread", "marathi",
        },
        "phrases": ("ms word",),
    },
    "gridcraft": {
        "name": "GridCraft",
        "path": "/gridcraft/",
        "desc": "स्प्रेडशीट, फ़ॉर्मूला और Excel/CSV इम्पोर्ट-एक्सपोर्ट।",
        "tokens": {
            "excel", "spreadsheet", "spreadsheets", "sheet", "csv", "formula", "formulas",
            "budget", "budgeting", "table", "pandas", "cleaning", "analytics",
        },
        "phrases": ("data analysis", "data cleaning"),
    },
    "deckcraft": {
        "name": "DeckCraft",
        "path": "/deckcraft/",
        "desc": "स्लाइड डेक बनाएं और प्रेज़ेंट करें — कुछ भी इंस्टॉल किए बिना।",
        "tokens": {"presentation", "presentations", "slide", "slides", "ppt", "pitch", "deck", "keynote"},
        "phrases": ("power point", "powerpoint"),
    },
    "cadcraft": {
        "name": "CADCraft",
        "path": "/cadcraft/",
        "desc": "2D CAD ड्रॉइंग, फ्लोर प्लान और डिज़ाइन ब्राउज़र में।",
        "tokens": {"cad", "autocad", "3d", "blueprint", "drafting", "floorplan", "dwg"},
        "phrases": ("floor plan", "floor plans", "cad drawing"),
    },
}
TOOLS_FALLBACK = ["pdfcraft", "wordcraft"]
TOOLS_ASIDE_RE = re.compile(r'\n*[ \t]*<aside class="free-tools".*?</aside>[ \t]*\n*', re.S)


def _normalise(text):
    return " " + re.sub(r"[^a-z0-9]+", " ", text.lower()).strip() + " "


TOOLS_PINNED = {
    # A single "Analytics" label should not replace the general-purpose panel
    # that this post already ships with.
    "bi-tools-comparison-hindi": TOOLS_FALLBACK,
}


def pick_tools(slug, title="", labels=()):
    """Choose at most two tools whose keywords really appear in the post."""
    if slug in TOOLS_PINNED:
        return list(TOOLS_PINNED[slug]), TOOLS_PINNED[slug] != TOOLS_FALLBACK
    text = _normalise(" ".join([slug.replace("-", " "), title, " ".join(labels)]))
    words = set(text.split())
    scored = []
    for key in TOOL_ORDER:
        info = TOOL_INFO[key]
        hits = len(words & info["tokens"])
        phrases = sum(2 for phrase in info["phrases"] if phrase.strip() and phrase.strip() in text)
        if hits + phrases:
            scored.append((hits + phrases, -TOOL_ORDER.index(key), key))
    if not scored:
        return TOOLS_FALLBACK, False
    scored.sort(reverse=True)
    return [key for _, _, key in scored[:2]], True


def tools_block(tool_keys, relevant=True):
    items = []
    for key in tool_keys:
        info = TOOL_INFO[key]
        items.append(
            '      <li><a href="{}" target="_blank" rel="noopener noreferrer">{}</a> — {}</li>'.format(
                info["path"], info["name"], info["desc"]
            )
        )
        if info.get("hub") and key == "pdfcraft":
            hub_path, hub_desc = info["hub"]
            items.append(
                '      <li><a href="{}" target="_blank" rel="noopener noreferrer">PDF टूल्स</a> — {}</li>'.format(
                    hub_path, hub_desc
                )
            )
    heading = TOOLS_HEADING_RELEVANT if relevant else TOOLS_HEADING_DEFAULT
    return (
        '    <aside class="free-tools" aria-label="Free tools">\n'
        f'      <p class="ft-title">{heading}</p>\n'
        "      <ul>\n"
        + "\n".join(items)
        + "\n      </ul>\n"
        f'      <p class="ft-note">{TOOLS_NOTE}</p>\n'
        "    </aside>"
    )


def _insert_tools_block(page, block):
    page = TOOLS_ASIDE_RE.sub("\n", page)
    start = page.find('<article class="post-body">')
    if start == -1:
        return page
    end = page.find("</article>", start)
    if end == -1:
        return page
    headings = [m.end() for m in re.finditer(r"</h2>", page[start:end])]
    pos = start + headings[1] if len(headings) >= 2 else end
    head = page[:pos].rstrip()
    # exactly one blank line on either side, so a re-run reproduces the page
    return head + "\n\n" + block + "\n\n" + page[pos:].lstrip("\n")


def apply_tools_blocks(posts_dir=None):
    """Add a small category-aware "Free Tools" panel to every post page.

    Idempotent: the previous panel is stripped before the new one is placed, so a
    changed keyword rule updates the page and re-runs never duplicate the block.
    Article text and the sources block are left untouched.
    """
    posts_dir = posts_dir or OUT_DIR
    changed = 0
    for name in sorted(os.listdir(posts_dir)):
        if not name.endswith(".html"):
            continue
        path = os.path.join(posts_dir, name)
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        title_match = re.search(r'<h1 class="post-title">(.*?)</h1>', page, re.S | re.I)
        title = html.unescape(re.sub(r"<[^>]+>", "", title_match.group(1))).strip() if title_match else ""
        labels = [
            html.unescape(re.sub(r"<[^>]+>", "", item)).strip()
            for item in re.findall(r'<span class="tag">(.*?)</span>', page, re.S | re.I)
        ]
        keys, relevant = pick_tools(name[:-5], title, labels)
        updated = _insert_tools_block(page, tools_block(keys, relevant))
        if updated != page:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(updated)
            changed += 1
    return changed


LINKS_PATH = os.path.join(ROOT, "tools", "post_sources.json")
META_DESC_PATH = os.path.join(ROOT, "tools", "meta_descriptions.json")
LINK_BLOCKS = (
    re.compile(r'\n?[ \t]*<h2 id="post-sources">.*?</ul>\n', re.S),
    re.compile(r'\n?[ \t]*<p class="post-related">.*?</p>\n', re.S),
)


def _source_blocks(entry):
    blocks = []
    if entry.get("sources"):
        items = "\n".join(
            '      <li><a href="{}" rel="nofollow noopener" target="_blank">{}</a></li>'.format(
                html.escape(source["url"], quote=True), html.escape(source["label"])
            )
            for source in entry["sources"]
        )
        blocks.append(
            '    <h2 id="post-sources">स्रोत</h2>\n    <ul class="post-sources">\n'
            + items
            + "\n    </ul>"
        )
    if entry.get("related"):
        links = [
            '<a href="/posts/{}.html">{}</a>'.format(
                html.escape(item["slug"], quote=True), html.escape(item["title"])
            )
            for item in entry["related"]
        ]
        joined = ", ".join(links[:-1]) + " aur " + links[-1] if len(links) > 1 else links[0]
        blocks.append(f'    <p class="post-related">Aage padhein: {joined}.</p>')
    return blocks


def apply_post_links(posts_dir=None):
    """Append official sources and 3 internal links to older posts.

    The article text is never touched: the generated block is replaced in place,
    so a changed mapping updates the page and re-runs stay idempotent.
    """
    posts_dir = posts_dir or OUT_DIR
    data = _read_json(LINKS_PATH, {})
    changed = 0
    for name in sorted(os.listdir(posts_dir)):
        if not name.endswith(".html"):
            continue
        slug = name[:-5]
        path = os.path.join(posts_dir, name)
        with open(path, encoding="utf-8") as handle:
            page = handle.read()

        stripped = page
        for pattern in LINK_BLOCKS:
            stripped = pattern.sub("", stripped)
        blocks = _source_blocks(data.get(slug) or {})
        if not blocks:
            updated = stripped
        else:
            pos = stripped.rfind("</article>")
            if pos == -1:
                continue
            head = stripped[:pos].rstrip()
            updated = head + "\n\n" + "\n".join(blocks) + "\n    " + stripped[pos:]
        if updated != page:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(updated)
            changed += 1
    return changed


def meta_desc_overrides():
    data = _read_json(META_DESC_PATH, {})
    return {k: v.strip() for k, v in data.items() if isinstance(v, str) and v.strip()}


def apply_meta_descriptions(posts_dir=None):
    """Keep hand-written meta descriptions on Blogger-synced post pages.

    Blogger rebuilds reset the description from the article text, so the
    overrides in tools/meta_descriptions.json are applied here for the plain
    meta tag as well as Open Graph, Twitter and JSON-LD copies.
    """
    overrides = meta_desc_overrides()
    posts_dir = posts_dir or OUT_DIR
    changed = 0
    for slug, description in overrides.items():
        path = os.path.join(posts_dir, f"{slug}.html")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        quoted = html.escape(description, quote=True)
        updated = re.sub(
            r'(<meta name="description" content=")[^"]*(")',
            lambda m: m.group(1) + quoted + m.group(2), page,
        )
        updated = re.sub(
            r'(<meta property="og:description" content=")[^"]*(")',
            lambda m: m.group(1) + quoted + m.group(2), updated, count=1,
        )
        updated = re.sub(
            r'(<meta name="twitter:description" content=")[^"]*(")',
            lambda m: m.group(1) + quoted + m.group(2), updated, count=1,
        )
        escaped = json.dumps(description, ensure_ascii=False)[1:-1]
        updated = re.sub(
            r'("description":")(?:[^"\\]|\\.)*(")',
            lambda m: m.group(1) + escaped + m.group(2), updated, count=1,
        )
        if updated != page:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(updated)
            changed += 1
    return changed


def main():
    if "--apply-links" in sys.argv[1:]:
        print("post sources/links applied:", apply_post_links(), "files")
        print("free tools blocks applied:", apply_tools_blocks(), "files")
        print("meta descriptions applied:", apply_meta_descriptions(), "files")
        return
    if "--apply-tools" in sys.argv[1:]:
        print("free tools blocks applied:", apply_tools_blocks(), "files")
        return
    if "--apply-flags" in sys.argv[1:]:
        print("audit flags applied:", apply_audit_flags(), "files")
        return
    feed_path = None
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        feed_path = args[0]
    feed = fetch_feed(feed_path)
    entries = feed["feed"].get("entry", [])
    if not entries:
        raise SystemExit("No entries in feed")

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(CSS_PATH, "w", encoding="utf-8") as handle:
        handle.write(POST_CSS)

    prepared = []
    used = {}
    for entry in entries:
        link = next((l["href"] for l in entry.get("link", []) if l.get("rel") == "alternate"), "")
        raw_slug = link.rstrip("/").split("/")[-1].replace(".html", "") or "post"
        raw_slug = re.sub(r"[^a-z0-9-]+", "-", raw_slug.lower()).strip("-") or "post"
        count = used.get(raw_slug, 0) + 1
        used[raw_slug] = count
        slug = raw_slug if count == 1 else f"{raw_slug}-{count}"
        labels = [c["term"] for c in entry.get("category", []) if c.get("term")]
        content = fix_known_leaks(entry.get("content", {}).get("$t", ""), slug)
        image_match = re.search(r'<img[^>]+src="([^"]+)"', content)
        prepared.append({
            "slug": slug,
            "url": link,
            "title": fix_known_leaks(
                html.unescape(entry.get("title", {}).get("$t", "")).strip(), slug
            ),
            "published": entry.get("published", {}).get("$t", ""),
            "labels": labels,
            "content": content,
            "image": image_match.group(1) if image_match else "",
        })

    url_to_slug = {p["url"]: f"posts/{p['slug']}.html" for p in prepared}

    meta_overrides = meta_desc_overrides()
    for post in prepared:
        if post["slug"] in audit_retired():
            continue
        try:
            dt = datetime.fromisoformat(post["published"].replace("Z", "+00:00"))
        except ValueError:
            dt = datetime.now()
        date_text = f"{dt.day} {dt.strftime('%B %Y')}"
        body = clean_content(post["content"], url_to_slug, post["title"])
        first_h1 = re.search(r"<h1\b[^>]*>(.*?)</h1\b>", body, flags=re.S | re.I)
        if first_h1 and first_h1.start() < 1200:
            heading_text = re.sub(r"<[^>]+>", "", first_h1.group(1))
            heading_text = re.sub(r"\s+", " ", html.unescape(heading_text)).strip().lower()
            title_text = re.sub(r"\s+", " ", post["title"]).strip().lower()
            if heading_text and (heading_text in title_text or title_text in heading_text):
                body = body[:first_h1.start()] + body[first_h1.end():]
        label_html = "".join(
            f'<span class="tag">{html.escape(label)}</span>' for label in post["labels"][:2]
        )
        body = strip_duplicate_title_heading(body, post["title"])
        # author byline is added by the template - drop any copy coming from the post body
        body = re.sub(r'<span\s+class="author"[^>]*>.*?</span>', '', body, flags=re.I | re.S)
        body = re.sub(r'<p>\s*<strong>\s*(?:लेखक|Author|By)\s*:?.*?</strong>\s*</p>', '', body, flags=re.I | re.S)
        body = post_seo.drop_placeholder_images(body)
        if post["slug"] not in audit_noindex():
            body = adsense.insert_units(body)
        excerpt = meta_overrides.get(post["slug"]) or post_seo.meta_description(body or post["title"])
        hero = post_seo.hero_html(post["slug"], post["title"])
        hero_path = post_seo.hero_image(post["slug"])[0]
        share_image = post_seo.first_usable_image(body) or post_seo.absolute(hero_path)
        seo_html = post_seo.seo_block(
            title=post["title"],
            description=excerpt,
            canonical=f"{SITE_URL}/posts/{post['slug']}.html",
            published=dt.isoformat(),
            modified=dt.isoformat(),
            labels=post["labels"],
            image=share_image,
            image_alt=post["title"],
            faq=post_seo.extract_faq(body),
        )
        page = PAGE.format(
            title=html.escape(post["title"]),
            description=html.escape(excerpt or post["title"]),
            url=html.escape(post["url"]),
            canonical=html.escape(f"{SITE_URL}/posts/{post['slug']}.html"),
            post_actions=post_actions(post['slug']),
            alt_en=alt_en(post['slug']),
            author=AUTHOR,
            year=dt.year,
            original=html.escape(post["url"]),
            label_html=label_html,
            iso=dt.isoformat(),
            date=date_text,
            hero_html=hero,
            share_top=share.block(
                f"{SITE_URL}/posts/{post['slug']}.html", post["title"], "hi", "यह पोस्ट शेयर करें"
            ),
            share_bottom=share.block(
                f"{SITE_URL}/posts/{post['slug']}.html", post["title"], "hi", "पसंद आया? दोस्तों को भेजें"
            ),
            seo_html=seo_html,
            adsense=adsense.SNIPPET,
            analytics=analytics.SNIPPET,
            body="\n".join(("      " + line) if line.strip() else "" for line in body.splitlines()),
        )
        if os.path.exists(os.path.join(LOCAL_SRC, f"{post['slug']}.json")):
            # Repo-owned post: tools/build_local_posts.py renders this slug.
            continue
        with open(os.path.join(OUT_DIR, f"{post['slug']}.html"), "w", encoding="utf-8") as handle:
            handle.write(page)

    with open("/tmp/vk-slugmap.json", "w", encoding="utf-8") as handle:
        json.dump(url_to_slug, handle, ensure_ascii=False, indent=1)

    if "--update-index" in sys.argv[1:]:
        cards = []
        for post in prepared:
            if post["slug"] in audit_retired():
                continue
            body = clean_content(post["content"], url_to_slug, post["title"])
            cards.append(summary_for(post, body))
        update_index(cards)
        print("homepage POSTS refreshed:", len(cards))

    print("audit flags applied:", apply_audit_flags(), "files")
    print("post sources/links applied:", apply_post_links(), "files")
    print("free tools blocks applied:", apply_tools_blocks(), "files")
    print("meta descriptions applied:", apply_meta_descriptions(), "files")

    retired_clean = 0
    for name in sorted(os.listdir(OUT_DIR)):
        if not name.endswith(".html"):
            continue
        path = os.path.join(OUT_DIR, name)
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        fixed = strip_retired_links(page)
        if fixed != page:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(fixed)
            retired_clean += 1
    print("retired links unwrapped:", retired_clean, "files")

    total = sum(os.path.getsize(os.path.join(OUT_DIR, f)) for f in os.listdir(OUT_DIR))
    print(f"posts written: {len(prepared)} | html bytes: {total} | css: {os.path.getsize(CSS_PATH)}")
    print("slug map: /tmp/vk-slugmap.json")


if __name__ == "__main__":
    main()
