#!/usr/bin/env python3
"""AdSense loader shared by the site generators.

Every page head includes this script so Google can verify the site and serve ads.
tools/build_posts.py and tools/course_builder.py insert SNIPPET while building;
tools/add_adsense.py adds it to the hand-written pages.
"""

import re

PUBLISHER_ID = "ca-pub-6586397768938605"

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
