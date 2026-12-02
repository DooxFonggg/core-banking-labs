#!/usr/bin/env python3
"""Replace `<!--RESP:name-->` markers in a chapter with the captured response.

    python3 docs/api/tools/fill.py 01

The response is never typed by hand: it is read from `raw/<chapter>/<NN>-<name>.json`
written by `capture.py`. A marker with no captured file fails the run, so a
chapter cannot claim a response it does not have.
"""
import argparse
import json
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
API_DIR = TOOLS.parent
MARKER = re.compile(r"<!--RESP:([a-z0-9-]+)-->")


def matches_name(chapter, name):
    """The raw file actually on disk, index included, so the reference can be opened."""
    for path in sorted((API_DIR / "raw" / chapter).glob(f"*-{name}.json")):
        return f"raw/{chapter}/{path.name}"
    return f"raw/{chapter}/{name}.json"


def captured(chapter, name):
    directory = API_DIR / "raw" / chapter
    matches = sorted(directory.glob(f"*-{name}.json"))
    if not matches:
        return None
    return json.loads(matches[0].read_text(encoding="utf-8"))


def block(payload, limit=40):
    body = payload.get("body")
    text = json.dumps(body, ensure_ascii=False, indent=2)
    lines = text.splitlines()
    if len(lines) > limit:
        head = "\n".join(lines[:limit])
        return (f"```json\n{head}\n```\n\n"
                f"*Còn {len(lines) - limit} dòng — đọc đầy đủ ở `docs/api/{payload['file']}`.*")
    return f"```json\n{text}\n```"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("chapter")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    chapter_file = next(API_DIR.glob(f"{args.chapter}-*.md"), None)
    if chapter_file is None:
        sys.exit(f"no chapter file for {args.chapter}")

    text = chapter_file.read_text(encoding="utf-8")
    missing = []

    def replace(match):
        name = match.group(1)
        payload = captured(args.chapter, name)
        if payload is None:
            missing.append(name)
            return match.group(0)
        payload["file"] = matches_name(args.chapter, name)
        return block(payload)

    filled = MARKER.sub(replace, text)
    remaining = len(MARKER.findall(filled))
    print(f"{chapter_file.name}: {len(MARKER.findall(text))} markers, {remaining} unresolved")
    if missing:
        print("missing captures: " + ", ".join(sorted(set(missing))))
        return 1
    if not args.check and filled != text:
        chapter_file.write_text(filled, encoding="utf-8")
        print("updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
