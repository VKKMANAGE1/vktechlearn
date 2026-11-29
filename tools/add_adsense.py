#!/usr/bin/env python3
"""Add the AdSense loader to the site's hand-written pages.

Generated pages already get it from their templates (tools/build_posts.py and
tools/course_builder.py); this script covers the root pages, toolkit, pdf and
img pages. It only touches pages that belong to this site and is safe to re-run.

    python3 tools/add_adsense.py
"""

import os

import adsense

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_DIRS = ["", "posts", "courses", "toolkit", "pdf", "img"]
SKIP_DIRS = {"bloom", "deploy", "tools", "openshorts", "librechat", "node_modules", ".git"}


def site_pages():
    for folder in SITE_DIRS:
        base = os.path.join(ROOT, folder) if folder else ROOT
        if not os.path.isdir(base):
            continue
        if folder:
            names = [os.path.join(base, name) for name in sorted(os.listdir(base))]
        else:
            names = [
                os.path.join(base, name)
                for name in sorted(os.listdir(base))
                if name.endswith(".html")
            ]
        for path in names:
            if os.path.isdir(path):
                for name in sorted(os.listdir(path)):
                    if name.endswith(".html"):
                        yield os.path.join(path, name)
            elif path.endswith(".html"):
                yield path


def main():
    added, updated, already = 0, 0, 0
    for path in site_pages():
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        if "VK Tech Learn" not in page or "</head>" not in page:
            continue
        if adsense.PUBLISHER_ID in page:
            already += 1
            continue
        new = adsense.inject(page)
        if new == page:
            continue
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(new)
        if "adsbygoogle.js" in page:
            updated += 1
        else:
            added += 1
    print(f"adsense: {added} pages got the loader, {updated} switched publisher id, {already} already correct")


if __name__ == "__main__":
    main()
