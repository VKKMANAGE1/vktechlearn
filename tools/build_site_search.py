#!/usr/bin/env python3
"""Builds site-search.js — the site-wide search index for the homepage search box.

It reads the real tool cards from the generated toolbox hubs (pdf/, img/, toolkit/),
the AI tools list and a list of static pages, so the homepage search stays in sync
with the site without hand-maintained copies.

Run:  python3 tools/build_site_search.py
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site-search.js")

CARD = re.compile(
    r'<a class="card" href="([^"]+)"[^>]*data-cat="([^"]*)"[^>]*>\s*'
    r'<div class="card-icon">[^<]*</div>\s*'
    r'<div class="eyebrow">[^<]*</div>\s*'
    r'<h3>(.*?)</h3>\s*<p>(.*?)</p>',
    re.S,
)
TOOLKIT_CARD = re.compile(
    r'<a class="card" href="([^"]+)">\s*'
    r'<div class="card-icon">[^<]*</div>\s*'
    r'<h3>(.*?)</h3>\s*<p>(.*?)</p>',
    re.S,
)
AI_TOOL = re.compile(
    r'<div class="tool(?: mini)?">.*?<h3><a href="([^"]+)"[^>]*>(.*?)</a></h3>\s*<p>(.*?)</p>',
    re.S,
)

# Extra keyword aliases so common words (hindi + english) find the right entry.
ALIASES = {
    "/pdf/": "pdf toolbox documents files",
    "/img/": "image toolbox photo pictures",
    "/toolkit/": "toolkit tools",
    "/ai-tools.html": "ai tools list artificial intelligence chatgpt gemini",
    "/shavi-ai/": "ai chat assistant chatbot",
    "/pdfcraft/": "pdf editor pdfcraft",
    "/photocraft/": "photo editor photocraft",
    "/wordcraft/": "word document editor wordcraft",
    "/gridcraft/": "spreadsheet excel gridcraft",
    "/deckcraft/": "slides presentation deckcraft",
    "/cadcraft/": "cad drawing cadcraft",
    "/youtube/": "youtube studio video",
}

PAGES = [
    ("/", "Home", "Latest tech posts, live crypto prices, free tools aur site search — sab ek jagah.", "Home"),
    ("/about.html", "About Us", "VK Tech Learn ke bare me — kaun likhta hai, kaise kaam hota hai aur kaunse topics cover hote hain.", "Page"),
    ("/contact.html", "Contact Us", "Sawal, suggestion ya business inquiry ke liye contact form aur email.", "Page"),
    ("/profile.html", "Author Profile — Vïnâý Kúshwâhå", "Blogger, digital marketer aur SEO specialist ka profile aur experience.", "Page"),
    ("/privacy-policy.html", "Privacy Policy", "Site cookies, analytics, AdSense ads aur aapke data ke bare me poori policy.", "Page"),
    ("/terms-conditions.html", "Terms & Conditions", "Site use karne ke rules, content rights aur liability ki sharten.", "Page"),
    ("/dmca-disclaimer.html", "Disclaimer / DMCA", "Content disclaimer aur copyright / DMCA request ka tarika.", "Page"),
    ("/courses/", "Free Courses", "Basic computer, MS Word, MS Excel aur ethical hacking ke free courses.", "Page"),
    ("/courses/basic-computer/", "Basic Computer Course", "Computer ka basic course — hardware, Windows, internet aur daily use, Hindi me.", "Page"),
    ("/courses/ethical-hacking/", "Ethical Hacking Course", "Ethical hacking ka free course — networking, Linux, recon aur security basics.", "Page"),
    ("/pdf/", "PDF Toolbox", "38 free PDF tools — merge, split, compress, cover size, KDP margins, OCR aur sign.", "Tool"),
    ("/img/", "Image Toolbox", "13 free image tools — compress, resize, crop, convert, remove background aur meme.", "Tool"),
    ("/toolkit/", "VK Toolkit", "23 small free tools — currency, age calculator, worksheet, drawing aur AI helpers.", "Tool"),
    ("/ai-tools.html", "AI Tools List", "2026 ke best AI tools ki list — image, video, writing, coding aur audio, Hindi me.", "Tool"),
    ("/pdfcraft/", "PdfCraft Editor", "Browser me chalne wala full PDF editor — text, image, form, sign aur OCR.", "Tool"),
    ("/photocraft/", "PhotoCraft Editor", "Browser me photo edit karein — filter, crop, text aur export, bina upload.", "Tool"),
    ("/wordcraft/", "WordCraft Editor", "Word document editor — letter, resume aur report banayen aur DOCX/PDF me save karein.", "Tool"),
    ("/gridcraft/", "GridCraft Spreadsheet", "Spreadsheet editor — formula, table aur CSV/Excel export, browser me.", "Tool"),
    ("/deckcraft/", "DeckCraft Slides", "Slides aur presentation banayen aur PPTX/PDF me download karein.", "Tool"),
    ("/cadcraft/", "CADCraft (CAD)", "2D CAD drawing tool — plan aur layout banayen, browser me free.", "Tool"),
    ("/shavi-ai/", "ShâVì AI Assistant", "Hindi AI assistant — sawal, content writing aur coding help, free.", "Tool"),
    ("/youtube/", "YouTube Studio", "Video title, description, tags aur thumbnail banane ke free tools.", "Tool"),
    ("vktechlearntoolkit", "VK ToolBox (100+ tools)", "100+ everyday web tools ek hi jagah — bina install, bilkul free.", "Tool"),
]

EXTERNAL = {
    "vktechlearntoolkit": "https://vktechlearntoolkit.blogspot.com/",
}


def clean(text):
    text = re.sub(r"<[^>]*>", " ", text or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def read(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return ""
    with open(full, encoding="utf-8") as handle:
        return handle.read()


def parse_cards(path, pattern, kind, keys=("url", "cat", "title", "desc")):
    entries = []
    for match in pattern.finditer(read(path)):
        groups = dict(zip(keys, match.groups()))
        entries.append({
            "t": clean(groups["title"]),
            "u": groups["url"].strip(),
            "d": clean(groups["desc"]),
            "c": clean(groups.get("cat", "")) or kind,
            "k": "tool",
        })
    return entries


def main():
    entries = []
    entries += parse_cards("pdf/index.html", CARD, "PDF")
    entries += parse_cards("img/index.html", CARD, "Image")
    entries += parse_cards("toolkit/index.html", TOOLKIT_CARD, "Tool", keys=("url", "title", "desc"))
    entries += parse_cards("ai-tools.html", AI_TOOL, "AI Tools", keys=("url", "title", "desc"))

    for path, title, desc, cat in PAGES:
        url = EXTERNAL.get(path, path)
        entries.append({
            "t": title,
            "u": url,
            "d": desc,
            "c": cat,
            "k": "page" if cat == "Page" or cat == "Home" else "tool",
            "x": ALIASES.get(path, ""),
        })

    seen = set()
    unique = []
    for entry in entries:
        if not entry["t"] or not entry["u"] or entry["u"] in seen:
            continue
        seen.add(entry["u"])
        unique.append(entry)

    lines = [
        "/* Generated by tools/build_site_search.py — do not edit by hand.",
        "   Index for the homepage live search: tools, pages and external tool hubs. */",
        "window.SITE_SEARCH = [",
    ]
    for entry in unique:
        lines.append("  " + json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + ",")
    lines.append("];")
    lines.append("")

    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))

    counts = {}
    for entry in unique:
        counts[entry["c"]] = counts.get(entry["c"], 0) + 1
    print("wrote site-search.js with", len(unique), "entries")
    print(", ".join(f"{key} {value}" for key, value in sorted(counts.items())))


if __name__ == "__main__":
    main()
