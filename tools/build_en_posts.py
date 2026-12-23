#!/usr/bin/env python3
"""Render English versions of posts into posts/en/.

Each translation lives in tools/en_posts/<slug>.json (metadata) plus
tools/en_posts/<slug>.html (article body). The rendered page is written to
posts/en/<slug>.html, which the Hindi page links through the "Read in English"
switch. Blogger sync never touches posts/en/, so these pages survive rebuilds.

Usage:
    python3 tools/build_en_posts.py              # render every English post
    python3 tools/build_en_posts.py --check      # fail if posts/en/ is stale
"""
import html
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_posts as bp  # noqa: E402  (shared templates)
import post_seo  # noqa: E402
import share  # noqa: E402

ROOT = bp.ROOT
SRC = os.path.join(ROOT, "tools", "en_posts")
OUT = bp.EN_DIR


def load_posts():
    posts = []
    if not os.path.isdir(SRC):
        return posts
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(SRC, name), encoding="utf-8") as handle:
            meta = json.load(handle)
        body_path = os.path.join(SRC, meta["slug"] + ".html")
        with open(body_path, encoding="utf-8") as handle:
            meta["content"] = handle.read()
        posts.append(meta)
    return posts


def hero_figure(meta, title):
    path = meta.get("hero", "")
    if not path or not os.path.exists(os.path.join(ROOT, path)):
        return ""
    alt = post_seo.clean_text(title, 110)
    caption = meta.get("hero_caption", "")
    cap = f"\n      <figcaption>{html.escape(caption)}</figcaption>" if caption else ""
    return (
        '    <figure class="post-hero">\n'
        f'      <img src="../../{path}" alt="{html.escape(alt)}" '
        f'width="{meta.get("hero_width", 1280)}" height="{meta.get("hero_height", 720)}" '
        f'loading="eager" decoding="async" fetchpriority="high">{cap}\n'
        "    </figure>"
    )


def render(meta):
    slug = meta["slug"]
    title = meta["title"]
    dt = datetime.fromisoformat(meta["published"])
    description = meta["description"]
    canonical = f"{bp.SITE_URL}/posts/en/{slug}.html"
    labels = meta.get("labels", [])
    body = meta["content"].strip()
    body = bp.adsense.insert_units(body)
    hero = hero_figure(meta, title)
    image = post_seo.absolute(meta.get("hero", "")) or post_seo.first_usable_image(body)
    label_html = "".join(f'<span class="tag">{html.escape(l)}</span>' for l in labels[:2])
    seo_html = post_seo.seo_block(
        title=title,
        description=description,
        canonical=canonical,
        published=dt.isoformat(),
        modified=dt.isoformat(),
        labels=labels,
        image=image,
        image_alt=title,
        lang="en",
        faq=post_seo.extract_faq(body),
    )
    alt_hi = (
        f'<link rel="alternate" hreflang="hi" href="{bp.SITE_URL}/posts/{slug}.html">\n'
        f'<meta property="og:locale:alternate" content="hi_IN">'
    )
    page = bp.PAGE_EN.format(
        slug=slug,
        title=html.escape(title),
        description=html.escape(description),
        canonical=html.escape(canonical),
        alt_hi=alt_hi,
        seo_html=seo_html,
        author=bp.AUTHOR,
        year=dt.year,
        label_html=label_html,
        iso=dt.isoformat(),
        date=f"{dt.day} {dt.strftime('%B %Y')}",
        hero_html=hero,
        share_top=share.block(canonical, title, "en", "Share this post"),
        share_bottom=share.block(canonical, title, "en", "Found it useful? Send it to a friend"),
        adsense=bp.adsense.SNIPPET,
        analytics=bp.analytics.SNIPPET,
        body="\n".join(("      " + line) if line.strip() else "" for line in body.splitlines()),
    )
    return bp.strip_retired_links(page)


def main():
    check = "--check" in sys.argv[1:]
    only = {a for a in sys.argv[1:] if not a.startswith("--")}
    stale = []
    os.makedirs(OUT, exist_ok=True)
    for meta in load_posts():
        if only and meta["slug"] not in only:
            continue
        page = render(meta)
        path = os.path.join(OUT, f"{meta['slug']}.html")
        current = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                current = handle.read()
        if current != page:
            stale.append(meta["slug"])
            if not check:
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(page)
        words = len(post_seo.clean_text(meta["content"]).split())
        print(f"{meta['slug']}: {words} words")
    if check:
        if stale:
            raise SystemExit("English posts out of date: " + ", ".join(stale))
        print("nothing to write")
        return
    print("english posts written:", len(stale) if stale else "no changes")


if __name__ == "__main__":
    main()
