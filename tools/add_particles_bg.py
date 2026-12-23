#!/usr/bin/env python3
"""Add the global particle background includes to every public HTML page.

Idempotent: adds
  - <link rel="stylesheet" href="/particles-bg.css"> in <head>
  - <div id="particles-js" aria-hidden="true"></div> right after <body>
  - <script src="/particles-bg.js" defer></script> before </body>
to each public page that does not have them yet.

Usage:
    python3 tools/add_particles_bg.py [--check]
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Public page families that are deployed to the live site.
TARGET_GLOBS = [
    "*.html",
    "posts/*.html",
    "posts/en/*.html",
    "toolkit/*.html",
    "pdf/*.html",
    "img/*.html",
    "courses/*.html",
    "courses/**/*.html",
    "estimate/index.html",
    "estimate/login.html",
]

HEAD_LINK = '<link rel="stylesheet" href="/particles-bg.css">'
BODY_DIV = '<div id="particles-js" aria-hidden="true"></div>'
FOOT_SCRIPT = '<script src="/particles-bg.js" defer></script>'


def target_files():
    seen = set()
    for pattern in TARGET_GLOBS:
        for path in sorted(glob.glob(os.path.join(ROOT, pattern), recursive=True)):
            rel = os.path.relpath(path, ROOT)
            if rel in seen:
                continue
            seen.add(rel)
            yield rel, path


def inject(text):
    """Return (new_text, changed)."""
    changed = False

    if "particles-bg.css" not in text:
        idx = text.lower().rfind("</head>")
        if idx != -1:
            text = text[:idx] + HEAD_LINK + "\n" + text[idx:]
            changed = True

    if 'id="particles-js"' not in text:
        m = re.search(r"<body\b[^>]*>", text, flags=re.I)
        if m:
            text = text[:m.end()] + "\n" + BODY_DIV + text[m.end():]
            changed = True

    if "particles-bg.js" not in text:
        idx = text.lower().rfind("</body>")
        if idx != -1:
            text = text[:idx] + FOOT_SCRIPT + "\n" + text[idx:]
            changed = True

    return text, changed


def main():
    check = "--check" in sys.argv
    updated = []
    skipped = []
    for rel, path in target_files():
        with open(path, encoding="utf-8") as fh:
            original = fh.read()
        new_text, changed = inject(original)
        if changed:
            updated.append(rel)
            if not check:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new_text)
        elif HEAD_LINK not in original or BODY_DIV not in original or FOOT_SCRIPT not in original:
            skipped.append(rel)
    if check:
        if updated:
            print(f"{len(updated)} page(s) missing particle background includes.")
            return 1
        print("All target pages have the particle background includes.")
        return 0
    print(f"Updated {len(updated)} page(s).")
    if skipped:
        print(f"Skipped (could not inject cleanly): {len(skipped)}")
        for rel in skipped[:20]:
            print("  " + rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
