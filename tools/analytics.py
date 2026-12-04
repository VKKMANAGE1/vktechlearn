#!/usr/bin/env python3
"""Google Analytics 4 (gtag.js) shared by the site generators.

One page-view tag per page, so the GA4 "Pages and screens" report shows which
posts and which tools actually get visitors — that is the data used to decide
where ads and affiliate links go.

The measurement id is the GA4 web stream already in use on this site
(toolkit/gemini-cheat-code.html). Override it with GA_MEASUREMENT_ID=... if a
different property should collect the data.

tools/build_posts.py, tools/build_local_posts.py, tools/build_en_posts.py and
tools/course_builder.py insert SNIPPET while building; tools/add_analytics.py
adds it to the hand-written pages.
"""

import os

GA_ID = os.environ.get("GA_MEASUREMENT_ID", "G-ZH3J4L1TH4").strip()

SNIPPET = (
    "<!-- Google Analytics 4: page views per post and per tool -->\n"
    '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>\n'
    "<script>\n"
    "  window.dataLayer = window.dataLayer || [];\n"
    "  function gtag(){dataLayer.push(arguments);}\n"
    "  gtag('js', new Date());\n"
    "  gtag('config', '" + GA_ID + "');\n"
    "</script>"
)


def inject(page):
    """Put the GA4 tag in <head>, idempotently.

    A page that already loads gtag.js (for example a hand-written tool page) is
    left alone, so the same snippet is never added twice.
    """
    if "</head>" not in page or "googletagmanager.com/gtag/js" in page:
        return page
    head, sep, tail = page.partition("</head>")
    return head + SNIPPET + "\n" + sep + tail
