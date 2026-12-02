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
    """The raw file actually on disk, index included, so the reference can be opened.

    There must be exactly one; capture.py prunes duplicates, so more than one
    means a scenario edit left a stale file and the wrong body could be filled.
    """
    matches = [path for path in sorted((API_DIR / "raw" / chapter).glob("*.json"))
               if re.sub(r"^\d+-", "", path.stem) == name]
    if len(matches) > 1:
        raise SystemExit(
            f"{len(matches)} captures for {chapter}/{name}: "
            + ", ".join(path.name for path in matches)
            + " — run `capture.py <chapter> --prune` first")
    return f"raw/{chapter}/{matches[0].name}" if matches else f"raw/{chapter}/{name}.json"


def captured(chapter, name):
    matches = [path for path in sorted((API_DIR / "raw" / chapter).glob("*.json"))
               if re.sub(r"^\d+-", "", path.stem) == name]
    if not matches:
        return None
    if len(matches) > 1:
        raise SystemExit(f"{len(matches)} captures for {chapter}/{name}; prune first")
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


BLOCK = re.compile(r"(\*\*Response thật[^*]*\*\*[^\n]*?)```json\n(.*?)\n```", re.S)


def refresh(chapter):
    """Re-inline every response block from the capture it was built from.

    A block is matched to a capture by comparing the JSON it contains with the
    body each raw file holds; hand-edited or truncated blocks match nothing and
    are reported instead of being silently kept.
    """
    chapter_file = next(API_DIR.glob(f"{chapter}-*.md"), None)
    if chapter_file is None:
        sys.exit(f"no chapter file for {chapter}")
    captures = {}
    for path in sorted((API_DIR / "raw" / chapter).glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        captures[path] = payload
    text = chapter_file.read_text(encoding="utf-8")
    replaced = unmatched = 0

    def repl(match):
        nonlocal replaced, unmatched
        try:
            current = json.loads(match.group(2))
        except json.JSONDecodeError:
            unmatched += 1
            return match.group(0)
        for path, payload in captures.items():
            if payload.get("body") == current:
                name = re.sub(r"^\d+-", "", path.stem)
                payload = dict(payload, file=f"raw/{chapter}/{path.name}")
                replaced += 1
                return match.group(1) + block(payload)
        unmatched += 1
        return match.group(0)

    updated = BLOCK.sub(repl, text)
    chapter_file.write_text(updated, encoding="utf-8")
    print(f"{chapter_file.name}: {replaced} blocks refreshed, {unmatched} unmatched")
    return 0 if unmatched == 0 else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("chapter")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--refresh", action="store_true",
                        help="re-inline each response block from the capture it came from")
    args = parser.parse_args()

    if args.refresh:
        return refresh(args.chapter)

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
