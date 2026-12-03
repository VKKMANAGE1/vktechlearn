#!/usr/bin/env python3
"""Add one AdSense ad unit to the toolbox (toolkit/) pages.

Generated post pages get their three units from tools/build_posts.py,
tools/build_local_posts.py and tools/build_en_posts.py through adsense.insert_units().
The toolkit pages are hand-written, so this script inserts a single unit after the
page hero (or right after <body> when there is no <header>). Safe to re-run: a page
that already carries a unit (class="ad-slot" or data-ad-slot) is left alone, and
policy pages are not touched.

    python3 tools/add_tool_ads.py [--check]
"""

import os
import sys

import adsense

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(ROOT, "toolkit")
# not tools themselves: the toolbox index and anything policy-like
SKIP = {"index.html"}


def tool_pages():
    for name in sorted(os.listdir(TOOLKIT)):
        if not name.endswith(".html") or name in SKIP:
            continue
        if "policy" in name or "terms" in name or "privacy" in name:
            continue
        yield os.path.join(TOOLKIT, name)


def main():
    check = "--check" in sys.argv[1:]
    changed = []
    for path in tool_pages():
        with open(path, encoding="utf-8") as handle:
            page = handle.read()
        if 'class="ad-slot"' in page or "data-ad-slot" in page:
            continue
        new = adsense.inject(page)  # loader in <head>, idempotent
        at = new.find("</header>")
        if at != -1:
            pos = at + len("</header>")
        else:
            body = new.find("<body")
            pos = new.find(">", body) + 1 if body != -1 else -1
        if pos <= 0:
            continue
        candidate = new[:pos] + "\n" + adsense.unit() + new[pos:]
        if candidate == page:
            continue
        changed.append(os.path.basename(path))
        if not check:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(candidate)
    if check:
        if changed:
            raise SystemExit("tool pages without an ad unit: " + ", ".join(changed))
        print("nothing to write")
        return
    print(f"toolkit: {len(changed)} pages got an ad unit")


if __name__ == "__main__":
    main()
