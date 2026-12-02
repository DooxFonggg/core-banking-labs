#!/usr/bin/env python3
"""Link and image gate for docs/. A doc that points at a missing file is a doc that lies.

    python3 docs/api/tools/check_docs.py      # exit 1 and list every broken target
"""
import pathlib
import re
import sys

DOCS = pathlib.Path(__file__).resolve().parents[2]
SKIP_DIRS = {"raw", "tools", "superpowers"}

LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)#]+?)(?:#[^)]*)?\)")
IMAGE = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']")
MD_IMAGE = re.compile(r"!\[[^\]]*\]\(([^)#]+?)(?:#[^)]*)?\)")


def targets(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    for match in (LINK, IMAGE, MD_IMAGE):
        for raw in match.findall(text):
            if raw.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            yield raw


def main():
    broken = []
    checked = 0
    for md in sorted(DOCS.rglob("*.md")):
        if any(part in SKIP_DIRS for part in md.relative_to(DOCS).parts):
            continue
        for raw in targets(md):
            checked += 1
            if not (md.parent / raw).resolve().exists():
                broken.append(f"{md.relative_to(DOCS.parent)} -> {raw}")
    print(f"{checked} links/images checked, {len(broken)} broken")
    for line in broken:
        print("  " + line)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
