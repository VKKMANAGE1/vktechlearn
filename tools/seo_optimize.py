#!/usr/bin/env python3
"""Fill the SEO gaps on static pages, tools and course pages.

Idempotent pass over the public HTML pages (posts are handled by
tools/apply_post_seo.py). It adds only what is missing:

  * robots meta (index, follow, max-image-preview:large)
  * meta description + canonical (toolkit pages)
  * Open Graph + Twitter card tags
  * RSS autodiscovery link
  * JSON-LD: WebApplication/WebPage + BreadcrumbList
  * alt text on logo images / decorative images
  * shorter titles + descriptions for toolkit tools

    python3 tools/seo_optimize.py
"""
import glob
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://vktechlearn.online"
DEFAULT_IMAGE = SITE + "/img/og-home.jpg"
ROBOTS = "index, follow, max-image-preview:large, max-snippet:-1"
RSS_LINK = (
    '<link rel="alternate" type="application/rss+xml" '
    'title="VK Tech Learn RSS" href="https://vktechlearn.online/feed.xml">'
)

TOOLS = {
    "age-calculator": (
        "Age Calculator — Free Online Age Calculator | VK Tech Learn",
        "Free age calculator — apni exact age years, months aur days me nikalein, next birthday countdown ke saath. No signup, browser me turant chalta hai.",
    ),
    "article-rewriter": (
        "AI Article Rewriter — Free Online Tool | VK Tech Learn",
        "AI Article Rewriter — apna article paste karein aur same meaning me naya, clean version paayein. Free online tool, koi login nahi.",
    ),
    "ascii-art": (
        "ASCII Art Generator — Free Text to ASCII Art | VK Tech Learn",
        "ASCII Art Generator — text ko stylish ASCII art banners me badlein, multiple fonts ke saath. Free online tool, browser me bina signup chalta hai.",
    ),
    "aura-ai": (
        "Aura AI Chat Assistant — Free AI Chat | VK Tech Learn",
        "Aura AI Chat Assistant — sawal poochhein, likhne aur padhne me madad lein. Free AI chat tool by VK Tech Learn, browser me chalta hai.",
    ),
    "case-converter": (
        "Case Converter — UPPERCASE, lowercase & Title Case | VK Tech Learn",
        "Case Converter — UPPERCASE, lowercase, Title Case aur Sentence case me text turant badlein. Free online tool, no signup, browser me chalta hai.",
    ),
    "currency-converter": (
        "Currency Converter — Free Online Exchange Rates | VK Tech Learn",
        "Currency Converter — live exchange rates ke saath different currencies ki value check karein. Free online tool by VK Tech Learn, no signup.",
    ),
    "drawing": (
        "Drawing App — Free Online Drawing Pad | VK Tech Learn",
        "Drawing App — browser me freehand sketch banayein, colors aur brush size badlein aur image download karein. Free online tool, no signup.",
    ),
    "file-upload": (
        "File Upload Manager — Free Online File Tool | VK Tech Learn",
        "File Upload Manager — files drag-and-drop karein, preview dekhein aur manage karein. Free browser tool by VK Tech Learn, no signup.",
    ),
    "grammar-checker": (
        "AI Grammar Checker — Free Online Tool | VK Tech Learn",
        "AI Grammar Checker — English sentences ki grammar, spelling aur punctuation galtiyan sudharein. Free online tool by VK Tech Learn, no signup.",
    ),
    "image-compressor": (
        "Image Compressor — Compress JPG, PNG & WebP Free | VK Tech Learn",
        "Image Compressor — photos ko quality ke saath chhote size me compress karein, JPG, PNG aur WebP support. Free aur private, browser me.",
    ),
    "image-pdf-export": (
        "Image to PDF Converter — Free Online Tool | VK Tech Learn",
        "Image to PDF Converter — multiple photos ko ek PDF file me convert karein. Free online tool by VK Tech Learn, no signup, browser me turant.",
    ),
    "image-resizer": (
        "Image Resizer — Resize Images Online Free | VK Tech Learn",
        "Image Resizer — photos ka width, height aur size custom set karein, quality maintain karte hue. Free online tool by VK Tech Learn, no signup.",
    ),
    "instagram-toolkit": (
        "Instagram Marketing Toolkit — Free Templates & Tools | VK Tech Learn",
        "Instagram Marketing Toolkit — captions, hashtags, bio aur post ideas ke liye free templates aur tools ek jagah. No signup, browser me.",
    ),
    "ip-lookup": (
        "IP Address Lookup — Check Your Public IP Free | VK Tech Learn",
        "IP Address Lookup — apna public IP, location, ISP aur device ki basic details free me check karein. Free online tool, no signup.",
    ),
    "meme-generator": (
        "Meme Generator — Create Memes Online Free | VK Tech Learn",
        "Meme Generator — photo par text likh kar custom meme banayein aur download karein. Free online tool by VK Tech Learn, browser me chalta hai.",
    ),
    "pdf-editing-toolbox": (
        "PDF Editing Toolbox — Free Browser PDF Tools | VK Tech Learn",
        "PDF Editing Toolbox — PDF merge, split, compress aur edit karne ke free browser tools ek jagah. No signup, files browser me hi rehti hain.",
    ),
    "photos-to-pdf": (
        "Photo Collage to A4 PDF — Free Online Converter | VK Tech Learn",
        "Photo Collage to A4 PDF — multiple photos ko A4 page collage me arrange karein aur PDF export karein. Free online tool, no signup.",
    ),
    "story-writer": (
        "AI Story Writer — Free Online Story Generator | VK Tech Learn",
        "AI Story Writer — ek idea ya prompt dein aur short story likhwayein. Free AI writing tool by VK Tech Learn, browser me chalta hai.",
    ),
    "typing-master": (
        "Typing Speed Test — Free Online Typing Game | VK Tech Learn",
        "Typing Speed Test — apni typing speed (WPM) aur accuracy check karein, bubble challenge ke saath. Free online typing game, no signup.",
    ),
    "worksheet": (
        "Worksheet Studio — Free Math Worksheet Generator | VK Tech Learn",
        "Worksheet Studio — printable math worksheets, answer keys, PDFs aur DOCX workbooks banayein. Free tool for teachers aur students.",
    ),
}

DESC_OVERRIDES = {
    "toolkit/gemini-cheat-code.html": "100+ Gemini AI prompt codes ka copy-paste library — writing tone, formatting, coding aur analysis ke liye ready commands, aasan explanation ke saath.",
    "toolkit/openshorts.html": "OpenShorts — long videos ko 9:16 Shorts, Reels aur TikTok me badalne wala free open-source tool: AI clip picking, auto captions aur reframing.",
    "toolkit/bitslogic-reel-automation.html": "BitsLogic Reel Automation — viral Shorts research, script, fact-check, video build aur Telegram approval ke saath upload scheduling ka open pipeline.",
    "toolkit/index.html": "23 free browser tools — AI chat, worksheet generator, drawing pad, currency converter, typing test, ASCII art, video clipper aur Shorts pipeline. No signup.",
    "courses/basic-computer/computer-software.html": "सॉफ्टवेयर के दो बड़े प्रकार — system software और application software, operating system का काम और रोज़मर्रा के उदाहरण आसान हिंदी में।",
    "courses/ethical-hacking/index.html": "Python के साथ ethical hacking सीखें — 20 lessons, 10 chapters aur 10 tests: recon, web exploits, password, Wi-Fi, malware analysis aur defense, आसान Hinglish में।",
}

PAGE_TYPES = {
    "about.html": "AboutPage",
    "contact.html": "ContactPage",
    "profile.html": "ProfilePage",
    "privacy-policy.html": "WebPage",
    "terms-conditions.html": "WebPage",
    "dmca-disclaimer.html": "WebPage",
}


def esc(value):
    return html.escape(value, quote=True)


def clean(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def canonical_for(path):
    if path == "index.html":
        return SITE + "/"
    if path.endswith("/index.html"):
        return SITE + "/" + path[: -len("index.html")]
    return SITE + "/" + path


def tool_kind(path):
    if path.startswith("toolkit/") or path.startswith("pdf/") or path.startswith("img/"):
        name = path.rsplit("/", 1)[-1]
        if name != "index.html":
            return "tool"
    return ""


def breadcrumb(canonical, name):
    crumbs = [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": clean(name)[:80], "item": canonical},
    ]
    return {"@type": "BreadcrumbList", "itemListElement": crumbs}


def build_schema(path, canonical, title, desc, existing_types):
    """Return JSON-LD dict for pages that have none, or None."""
    name = clean(re.split(r"\s+[|—-]\s+", title)[0]) or "VK Tech Learn"
    kind = tool_kind(path)
    graph = []
    if kind == "tool":
        graph.append({
            "@type": "WebApplication",
            "@id": canonical + "#app",
            "name": name,
            "url": canonical,
            "description": desc,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Any (web browser)",
            "browserRequirements": "Requires JavaScript",
            "inLanguage": "en",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
            "publisher": {"@id": SITE + "/#organization"},
        })
    else:
        page_type = PAGE_TYPES.get(path)
        if not page_type and path.startswith("courses/"):
            page_type = "Course" if path.endswith("/index.html") else "WebPage"
        if path.startswith("toolkit/"):
            page_type = "CollectionPage"
        node = {
            "@type": page_type or "WebPage",
            "@id": canonical + "#webpage",
            "url": canonical,
            "name": clean(title),
            "description": desc,
            "isPartOf": {"@id": SITE + "/#website"},
            "inLanguage": "hi" if path.startswith("courses/") or path in PAGE_TYPES and path != "profile.html" else "en",
        }
        graph.append(node)
    graph.append(breadcrumb(canonical, name))
    return {"@context": "https://schema.org", "@graph": graph}


def add_head_tags(page, tags):
    """Insert a list of head tag strings right before the first </head>."""
    if not tags:
        return page
    block = "\n".join(tags)
    idx = page.lower().find("</head>")
    if idx < 0:
        return page
    return page[:idx] + block + "\n" + page[idx:]


def fix_alt(page):
    def repl(match):
        tag = match.group(0)
        if re.search(r"\balt\s*=", tag, re.I):
            return tag
        alt = "VK Tech Learn" if "logo.png" in tag.lower() else ""
        return tag[:-1].rstrip() + f' alt="{alt}">' if tag.endswith(">") else tag
    return re.sub(r"<img\b[^>]*>", repl, page, flags=re.I)


def process(path, stats):
    full = os.path.join(ROOT, path)
    with open(full, encoding="utf-8") as handle:
        page = handle.read()
    original = page
    head_match = re.search(r"<head[^>]*>(.*?)</head>", page, re.S | re.I)
    if not head_match:
        return
    head = head_match.group(1)
    if re.search(r'name=["\']robots["\'][^>]*noindex', head, re.I) or "http-equiv=\"refresh\"" in head.lower():
        return
    lang = "en" if re.search(r'<html[^>]*\blang="en"', page[:300], re.I) else "hi"
    title_m = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
    title = clean(title_m.group(1)) if title_m else ""
    desc_m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', page, re.I)
    desc = clean(desc_m.group(1)) if desc_m else ""
    canonical_m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', head, re.I)
    canonical = canonical_m.group(1) if canonical_m else canonical_for(path)

    # Toolkit pages: shorter title + unique description.
    if path.startswith("toolkit/") and path.rsplit("/", 1)[-1] != "index.html":
        slug = path.rsplit("/", 1)[-1].replace(".html", "")
        if slug in TOOLS:
            new_title, new_desc = TOOLS[slug]
            if title_m and title != new_title:
                tm = re.search(r"<title[^>]*>.*?</title>", page, re.S | re.I)
                page = page[:tm.start()] + f"<title>{esc(new_title)}</title>" + page[tm.end():]
                title = new_title
            dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]*>', page, re.I)
            if dm:
                if desc != new_desc:
                    page = page[:dm.start()] + f'<meta name="description" content="{esc(new_desc)}">' + page[dm.end():]
                desc = new_desc
            else:
                desc = new_desc
                page = add_head_tags(page, [f'<meta name="description" content="{esc(desc)}">'])
    if path in DESC_OVERRIDES and desc != DESC_OVERRIDES[path]:
        desc = DESC_OVERRIDES[path]
        if desc_m:
            # meta tag may have moved after earlier edit; find it again
            dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'][^"\']*["\'][^>]*>', page, re.I)
            if dm:
                page = page[:dm.start()] + f'<meta name="description" content="{esc(desc)}">' + page[dm.end():]
        else:
            page = add_head_tags(page, [f'<meta name="description" content="{esc(desc)}">'])

    # Re-read head after edits.
    head = re.search(r"<head[^>]*>(.*?)</head>", page, re.S | re.I).group(1)
    tags = []
    if not re.search(r'name=["\']robots["\']', head, re.I):
        tags.append(f'<meta name="robots" content="{ROBOTS}">')
    if not re.search(r'rel=["\']canonical["\']', head, re.I):
        tags.append(f'<link rel="canonical" href="{esc(canonical)}">')
    if not re.search(r'rel=["\']alternate["\'][^>]*application/rss\+xml', head, re.I):
        tags.append(RSS_LINK)
    og_title = clean(title)
    if not re.search(r'property=["\']og:type["\']', head, re.I):
        tags.append('<meta property="og:type" content="website">')
    if not re.search(r'property=["\']og:site_name["\']', head, re.I):
        tags.append('<meta property="og:site_name" content="VK Tech Learn">')
    if not re.search(r'property=["\']og:locale["\']', head, re.I):
        tags.append('<meta property="og:locale" content="%s">' % ("en_IN" if lang == "en" else "hi_IN"))
    if not re.search(r'property=["\']og:title["\']', head, re.I):
        tags.append(f'<meta property="og:title" content="{esc(og_title)}">')
    if desc and not re.search(r'property=["\']og:description["\']', head, re.I):
        tags.append(f'<meta property="og:description" content="{esc(desc)}">')
    if not re.search(r'property=["\']og:url["\']', head, re.I):
        tags.append(f'<meta property="og:url" content="{esc(canonical)}">')
    image_m = re.search(r'property=["\']og:image["\'][^>]*content=["\']([^"\']+)', head, re.I)
    if not image_m:
        tags.append(f'<meta property="og:image" content="{DEFAULT_IMAGE}">')
        tags.append('<meta property="og:image:width" content="1200">')
        tags.append('<meta property="og:image:height" content="630">')
        tags.append(f'<meta property="og:image:alt" content="{esc(og_title)}">')
    if not re.search(r'name=["\']twitter:card["\']', head, re.I):
        tags.append('<meta name="twitter:card" content="summary_large_image">')
        tags.append(f'<meta name="twitter:title" content="{esc(og_title)}">')
        if desc:
            tags.append(f'<meta name="twitter:description" content="{esc(desc)}">')
        tags.append(f'<meta name="twitter:image" content="{esc(image_m.group(1) if image_m else DEFAULT_IMAGE)}">')

    if "application/ld+json" not in head:
        schema = build_schema(path, canonical, title, desc, set())
        if schema:
            tags.append(
                '<script type="application/ld+json">'
                + json.dumps(schema, ensure_ascii=False, separators=(",", ":"))
                + "</script>"
            )
    page = add_head_tags(page, tags)
    page = fix_alt(page)
    if page != original:
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(page)
        stats["changed"] += 1
        stats["tags"] += len(tags)


def main():
    files = []
    for pattern in ("*.html", "toolkit/*.html", "pdf/*.html", "img/*.html", "courses/*.html", "courses/*/*.html"):
        files += glob.glob(os.path.join(ROOT, pattern))
    paths = sorted({os.path.relpath(f, ROOT).replace(os.sep, "/") for f in files})
    paths = [p for p in paths if not p.startswith("estimate/") and p != "404.html"]
    stats = {"changed": 0, "tags": 0}
    for path in paths:
        process(path, stats)
    print(f"checked {len(paths)} pages | updated {stats['changed']} | tags added ~{stats['tags']}")


if __name__ == "__main__":
    main()
