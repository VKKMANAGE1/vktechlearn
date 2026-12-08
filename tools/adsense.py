#!/usr/bin/env python3
"""AdSense loader shared by the site generators.

Every page head includes this script so Google can verify the site and serve ads.
tools/build_posts.py and tools/course_builder.py insert SNIPPET while building;
tools/add_adsense.py adds it to the hand-written pages.
"""

import os
import re

PUBLISHER_ID = "ca-pub-6586397768938605"

# Responsive display unit from the AdSense dashboard. The same unit is reused at
# every placement; override with ADSENSE_SLOT=... if a different unit is created.
AD_SLOT = os.environ.get("ADSENSE_SLOT", "8337060098").strip()

SNIPPET = (
    '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
    + PUBLISHER_ID
    + '"\n     crossorigin="anonymous"></script>'
)


def inject(page):
    """Put the AdSense loader in <head>, idempotently.

    A page that already loads AdSense with another publisher id is switched to
    PUBLISHER_ID instead of getting a second loader script.
    """
    if "</head>" not in page:
        return page
    if "adsbygoogle.js" in page:
        if PUBLISHER_ID in page:
            return page
        return re.sub(r"ca-pub-\d+", PUBLISHER_ID, page)
    head, sep, tail = page.partition("</head>")
    return head + SNIPPET + "\n" + sep + tail


# --- ad units ---------------------------------------------------------------
#
# Placement policy (AdSense-friendly):
#   * never inside the first paragraph of the intro - the reader gets the answer first
#   * never on policy pages (privacy, terms, dmca, about, contact)
#   * three units per article: after the intro, in the middle, at the end

AD_STYLE = (
    "margin:1.9rem 0;padding:.2rem 0;text-align:center;"
    "min-height:100px;clear:both"
)
AD_LABEL_STYLE = (
    "display:block;font-size:.62rem;letter-spacing:.18em;text-transform:uppercase;"
    "color:#8ea0b8;opacity:.65;margin-bottom:.35rem"
)
AD_INS_STYLE = "display:block;width:100%"

# Articles shorter than this keep one ad unit (end of article) instead of three.
SHORT_WORDS = int(os.environ.get("ADSENSE_SHORT_WORDS", "700"))


def unit(label=True):
    """One responsive ad unit (ins + push). Safe to repeat on the same page."""
    tag = (
        f'<span style="{AD_LABEL_STYLE}">Advertisement</span>' if label else ""
    )
    return (
        f'<div class="ad-slot" style="{AD_STYLE}">'
        f"{tag}"
        f'<ins class="adsbygoogle" style="{AD_INS_STYLE}" '
        f'data-ad-client="{PUBLISHER_ID}" data-ad-slot="{AD_SLOT}" '
        'data-ad-format="auto" data-full-width-responsive="true"></ins>'
        "<script>(adsbygoogle = window.adsbygoogle || []).push({});</script>"
        "</div>"
    )


def insert_units(body):
    """Put intro / middle / end ad units into an article body (idempotent).

    Short articles get a single unit at the end: AdSense treats a page whose ads
    outnumber its text as low-value, so ad density follows article length.
    """
    if not body or 'class="ad-slot"' in body:
        return body
    if len(re.sub(r"<[^>]+>", " ", body).split()) < SHORT_WORDS:
        return body + "\n" + unit()
    ends = [m.end() for m in re.finditer(r"</p\s*>", body, flags=re.I)]
    if not ends:
        return body + "\n" + unit()
    total = len(body)
    # 1. after the opening paragraph (the quick-answer block stays readable)
    intro_at = ends[0] if total > 1200 else None
    # 2. the paragraph that falls nearest to the middle of the article
    middle_at = None
    if len(ends) >= 3:
        candidates = [e for e in ends if 0.35 * total <= e <= 0.7 * total]
        if not candidates:
            candidates = ends[1:-1]
        if candidates:
            middle_at = min(candidates, key=lambda e: abs(e - total / 2))
            if intro_at is not None and middle_at - intro_at < 700:
                middle_at = None
    # 3. end of the article
    pieces, last, units = [], 0, 0
    plan = []
    if intro_at is not None:
        plan.append(intro_at)
    if middle_at is not None:
        plan.append(middle_at)
    for pos in sorted(set(plan)):
        pieces.append(body[last:pos])
        pieces.append("\n" + unit() + "\n")
        last = pos
        units += 1
    pieces.append(body[last:])
    out = "".join(pieces) + "\n" + unit()
    return out


def inject_unit(page, marker="<body"):
    """Add one ad unit to a hand-written page, right after its <body> tag."""
    if 'class="ad-slot"' in page or "data-ad-slot" in page:
        return page
    at = page.find(marker)
    if at == -1:
        return page
    gt = page.find(">", at)
    if gt == -1:
        return page
    return page[: gt + 1] + "\n" + unit() + page[gt + 1 :]
