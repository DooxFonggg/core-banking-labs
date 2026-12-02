#!/usr/bin/env python3
"""Generate appendix A: one row per Fineract operation, with chapter and tier.

Reads `raw/fineract.json` (the spec the stack serves) and `tools/tiers.json`
(which tags belong to which chapter, and which operations get the full
six-block treatment). Fails loudly when the index stops covering the spec.

    python3 docs/api/tools/gen_index.py            # write appendix A
    python3 docs/api/tools/gen_index.py --check    # verify coverage only
    python3 docs/api/tools/gen_index.py --json     # machine-readable rows
"""
import argparse
import json
import pathlib
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
API_DIR = TOOLS.parent
SPEC = API_DIR / "raw" / "fineract.json"
TIERS = TOOLS / "tiers.json"
OUT = API_DIR / "appendix-a-endpoint-index.md"

METHODS = ("get", "post", "put", "delete", "patch")

# Why these operations are not written out in full: they are copies of a
# canonical operation, or machinery nobody calls by hand.
BULK_SUFFIXES = ("uploadtemplate", "downloadtemplate")
INTERNAL_PREFIX = "/v1/internal"
LAB_NEEDS_CONFIG = {
    "SMS", "Notification", "Hooks", "External Services",
    "Credit Bureau Integration", "Inter Operation", "Tenant OIDC Configuration",
    "Internal COB", "Working Capital Loan Internal COB Api",
}


def load():
    for path in (SPEC, TIERS):
        if not path.exists():
            sys.exit(f"missing {path} — run docs/api/tools/fetch_spec.sh first")
    return json.loads(SPEC.read_text(encoding="utf-8")), json.loads(TIERS.read_text(encoding="utf-8"))


def tier_of(method, path, t1):
    key = f"{method} {path}"
    if "external-id" in path:
        return "T3-mirror"
    if path.endswith(BULK_SUFFIXES):
        return "T3-bulk"
    if path.startswith(INTERNAL_PREFIX):
        return "T3-internal"
    if path.endswith("/template"):
        return "T2-template"
    return "T1" if key in t1 else "T2"


def build(spec, tiers):
    tag_to_chapter = {}
    t1_by_chapter = {}
    for chapter, meta in tiers["chapters"].items():
        t1_by_chapter[chapter] = set(meta.get("t1", []))
        for tag in meta["tags"]:
            tag_to_chapter[tag] = chapter

    rows, seen = [], set()
    for path, item in spec["paths"].items():
        for method in item:
            if method not in METHODS:
                continue
            verb = method.upper()
            key = f"{verb} {path}"
            if key in seen:
                sys.exit(f"duplicate operation in spec: {key}")
            seen.add(key)
            op = item[method]
            tags = op.get("tags") or []
            if any(tag.startswith("Working Capital") for tag in tags):
                chapter = "10"
            elif not tags:
                chapter = "09"  # untagged: internal machinery
            else:
                chapter = tag_to_chapter.get(tags[0])
                if chapter is None:
                    sys.exit(f"tag {tags[0]!r} has no chapter in tiers.json (path {path})")
            rows.append({
                "method": verb,
                "path": path,
                "tag": tags[0] if tags else "—",
                "summary": op.get("summary") or "—",
                "chapter": chapter,
                "tier": tier_of(verb, path, t1_by_chapter[chapter]),
                "lab": "cần cấu hình" if tags and tags[0] in LAB_NEEDS_CONFIG else "ok",
            })
    rows.sort(key=lambda r: (r["chapter"], r["path"], r["method"]))
    return rows


def render(rows, spec_version):
    totals = {}
    for row in rows:
        totals[row["chapter"]] = totals.get(row["chapter"], 0) + 1
    lines = [
        "# Phụ lục A — Index toàn bộ endpoint",
        "",
        f"> Sinh tự động từ `raw/fineract.json` (`{spec_version}`) bằng `tools/gen_index.py`.",
        "> Sửa tay file này sẽ bị ghi đè ở lần chạy sau.",
        "",
        f"**{len(rows)} operation** trên {len({r['path'] for r in rows})} path.",
        "",
        "| Chương | Số operation |",
        "| :-: | ---: |",
    ]
    titles = {
        "01": "xác thực & danh tính", "02": "tổ chức & master data", "03": "khách hàng",
        "04": "nhóm & trung tâm", "05": "sản phẩm", "06": "tiết kiệm & tiền gửi",
        "07": "tín dụng", "08": "kế toán", "09": "vận hành", "10": "module mở rộng",
    }
    for chapter in sorted(totals):
        lines.append(f"| {chapter} — {titles[chapter]} | {totals[chapter]} |")
    lines += [
        "",
        "**Tầng:** `T1` = mục đầy đủ 6 khối · `T2` = 3 khối gọn · `T2-template` = schema form · "
        "`T3-mirror` = bản sao theo `externalId` · `T3-bulk` = Excel · `T3-internal` = máy móc nội bộ.",
        "",
        "| # | Method | Path | Tag | Summary | Chương | Tầng | Lab |",
        "| ---: | :--- | :--- | :--- | :--- | :-: | :--- | :--- |",
    ]
    for index, row in enumerate(rows, 1):
        lines.append(
            f"| {index} | `{row['method']}` | `{row['path']}` | {row['tag']} | "
            f"{' '.join(row['summary'].split()).replace('|', '/')} | {row['chapter']} | `{row['tier']}` | {row['lab']} |"
        )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    spec, tiers = load()
    rows = build(spec, tiers)

    if args.json:
        print(json.dumps(rows, ensure_ascii=False))
        return 0

    total = len(rows)
    duplicates = total - len({(r["method"], r["path"]) for r in rows})
    unassigned = sum(1 for r in rows if not r["chapter"] or not r["tier"])
    summary = f"{total}/971 indexed, {duplicates} duplicate, {unassigned} unassigned"
    print(summary)

    if args.check:
        # Check the file, not just the spec: a row that wraps would render as two
        # lines and a reader counting rows would see fewer than 971.
        if not OUT.exists():
            print(f"missing {OUT.name} — run without --check")
            return 1
        written = sum(1 for line in OUT.read_text(encoding="utf-8").splitlines()
                      if line.startswith("| ") and line.count("|") == 9
                      and line.split("|")[1].strip().isdigit())
        if written != total:
            print(f"{OUT.name} has {written} rows, spec has {total}")
            return 1
        return 0 if (total, duplicates, unassigned) == (971, 0, 0) else 1

    version = spec.get("info", {}).get("version", "unknown")
    OUT.write_text(render(rows, version), encoding="utf-8")
    print(f"wrote {OUT.relative_to(API_DIR.parent.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
