#!/usr/bin/env python3
"""Add the intro / middle / end ad units to already-generated post pages.

tools/build_posts.py needs the Blogger feed, so a machine without feed access can
still bring the existing pages up to date: this script finds every post's
<article class="post-body"> body and runs the same adsense.insert_units() the
generator uses, so the markup is identical to what the next sync produces.

    python3 tools/add_post_ads.py [--check]
"""

import os
import re
import sys

import adsense

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "posts")
ARTICLE = re.compile(r'(<article class="post-body">)(.*?)(</article>)', re.S | re.I)


def pages():
    for name in sorted(os.listdir(POSTS)):
        if name.endswith(".html"):
            yield os.path.join(POSTS, name)
    en = os.path.join(POSTS, "en")
    if os.path.isdir(en):
        for name in sorted(os.listdir(en)):
            if name.endswith(".html"):
                yield os.path.join(en, name)


def main():
    check = "--check" in sys.argv[1:]
    changed = []
    for path in pages():
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        if 'class="ad-slot"' in page:
            continue
        match = ARTICLE.search(page)
        if not match:
            continue
        body = match.group(2)
        new_body = adsense.insert_units(body)
        if new_body == body:
            continue
        changed.append(os.path.relpath(path, ROOT))
        if check:
            continue
        page = page[: match.start(2)] + new_body + page[match.end(2) :]
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(page)
    if check:
        if changed:
            raise SystemExit("post pages without ad units: " + ", ".join(changed))
        print("nothing to write")
        return
    print(f"posts: {len(changed)} pages got ad units")


if __name__ == "__main__":
    main()
