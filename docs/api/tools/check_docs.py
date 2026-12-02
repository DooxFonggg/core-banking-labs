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


INLINE_FENCE = re.compile(r"\*\*[^*]+\*\*[ ]+```")


def fence_problems(path):
    """Fences must open on their own line, or the tail of the file becomes code.

    `**Response thật.** ```json` is an inline code span, not a fence: its
    closing ``` then opens a fence that swallows every image and heading after
    it. That is how chapters lost their screenshots while the markdown still
    looked correct.
    """
    problems = []
    text = path.read_text(encoding="utf-8")
    for number, line in enumerate(text.splitlines(), 1):
        if INLINE_FENCE.search(line):
            problems.append(f"{path.name}:{number}: fence opens inline with text")
    inside, opened = False, None
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            inside, opened = (False, None) if inside else (True, number)
        elif inside and "<img" in line:
            problems.append(f"{path.name}:{number}: <img> inside code fence from line {opened}")
    if inside:
        problems.append(f"{path.name}: file ends inside a code fence opened at line {opened}")
    return problems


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
    fence = []
    for md in sorted(DOCS.rglob("*.md")):
        if any(part in SKIP_DIRS for part in md.relative_to(DOCS).parts):
            continue
        fence.extend(fence_problems(md))
    print(f"{checked} links/images checked, {len(broken)} broken, {len(fence)} fence problem(s)")
    for line in broken + fence:
        print("  " + line)
    return 1 if broken or fence else 0


if __name__ == "__main__":
    sys.exit(main())
