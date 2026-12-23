#!/usr/bin/env python3
"""Add FAQPage JSON-LD to existing post pages (Hindi + English).

Reads the visible FAQ section (h3 question + answer) and appends a FAQPage
node to the post's existing JSON-LD graph. Other head tags stay untouched.
Idempotent: re-running refreshes the FAQPage node only.

    python3 tools/add_faq_schema.py
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import post_seo  # noqa: E402


def main():
    pages = sorted(glob.glob(os.path.join(ROOT, "posts", "*.html"))) + sorted(
        glob.glob(os.path.join(ROOT, "posts", "en", "*.html"))
    )
    changed = 0
    with_faq = 0
    for path in pages:
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        new_page = post_seo.inject_faq_schema(page)
        if '"FAQPage"' in new_page:
            with_faq += 1
        if new_page != page:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(new_page)
            changed += 1
    print(f"posts checked: {len(pages)} | FAQ schema present: {with_faq} | updated: {changed}")


if __name__ == "__main__":
    main()
