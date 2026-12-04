#!/usr/bin/env python3
"""Add the GA4 page-view tag to the site's hand-written pages.

Generated pages get it from their templates (tools/build_posts.py,
tools/build_local_posts.py, tools/build_en_posts.py, tools/course_builder.py);
this covers the root pages, posts, courses, toolkit, pdf and img pages. Pages
that already load gtag.js are skipped, so it is safe to re-run.

    python3 tools/add_analytics.py [--check]
"""

import os
import sys

import analytics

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
    check = "--check" in sys.argv[1:]
    missing, already = [], 0
    for path in site_pages():
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        if "</head>" not in page:
            continue
        if "googletagmanager.com/gtag/js" in page:
            already += 1
            continue
        missing.append(os.path.relpath(path, ROOT))
        if check:
            continue
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(analytics.inject(page))
    if check:
        if missing:
            raise SystemExit("pages without the GA4 tag: " + ", ".join(missing))
        print("nothing to write")
        return
    print(f"analytics: {len(missing)} pages got the GA4 tag, {already} already had it")


if __name__ == "__main__":
    main()
