#!/usr/bin/env python3
"""JSON helper for the Fineract lab scripts.

Exists so the scripts need only python3 (present on WSL/macOS/Linux) instead of
pulling in jq. Reads JSON on stdin.

Subcommands:
  get KEY          print a top-level field (fails if missing)
  len              print array length (accepts {"pageItems": [...]})
  items            print the array as compact JSON
  offices          print one line per office: id<TAB>name
  journal          print the Debit/Credit table for journal entries
  journal-check    print "debit credit ok" for the balance assertion
"""
import json
import sys


def _array(doc):
    """Fineract returns either a bare array or a page wrapper."""
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        return doc.get("pageItems") or []
    return []


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raw = sys.stdin.read()
    try:
        doc = json.loads(raw) if raw.strip() else None
    except json.JSONDecodeError as exc:
        print(f"invalid JSON: {exc}", file=sys.stderr)
        return 2

    if cmd == "get" or cmd == "path":
        key = sys.argv[2]
        # "path" walks dotted keys, e.g. summary.accountBalance
        parts = key.split(".") if cmd == "path" else [key]
        value = doc
        for part in parts:
            if not isinstance(value, dict) or part not in value:
                print(f"missing field '{key}' in: {raw[:300]}", file=sys.stderr)
                return 1
            value = value[part]
        # Objects/arrays must stay valid JSON so callers can pipe them onward.
        print(json.dumps(value) if isinstance(value, (dict, list)) else value)
        return 0

    if cmd == "len":
        print(len(_array(doc)))
        return 0

    if cmd == "items":
        print(json.dumps(_array(doc)))
        return 0

    if cmd == "find":
        # find KEY VALUE [IDKEY] — first matching element's id (default: id)
        key, value = sys.argv[2], sys.argv[3]
        id_key = sys.argv[4] if len(sys.argv) > 4 else "id"
        for item in _array(doc):
            if str(item.get(key)) == value:
                print(item.get(id_key))
                return 0
        return 1

    if cmd == "offices":
        for office in _array(doc):
            print(f"{office.get('id')}\t{office.get('name')}")
        return 0

    if cmd == "journal":
        rows = _array(doc)
        if not rows:
            print("  (no journal entries)")
            return 0
        print(f"{'DATE':<12} {'GL':<8} {'ACCOUNT':<32} {'TYPE':<7} {'AMOUNT':>14}")
        print(f"{'-' * 12} {'-' * 8} {'-' * 32} {'-' * 7} {'-' * 14}")
        for row in rows:
            entry = row.get("entryType") or {}
            raw_date = row.get("transactionDate")
            # Fineract returns dates as [year, month, day].
            if isinstance(raw_date, list) and len(raw_date) == 3:
                date = f"{raw_date[0]:04d}-{raw_date[1]:02d}-{raw_date[2]:02d}"
            else:
                date = str(raw_date or "-")
            print(
                f"{date:<12} "
                f"{str(row.get('glAccountCode', '-')):<8} "
                f"{str(row.get('glAccountName', '-'))[:32]:<32} "
                f"{str(entry.get('value', '-')):<7} "
                f"{row.get('amount', 0):>14}"
            )
        return 0

    if cmd == "journal-check":
        rows = _array(doc)
        debit = sum(r.get("amount", 0) for r in rows if (r.get("entryType") or {}).get("value") == "DEBIT")
        credit = sum(r.get("amount", 0) for r in rows if (r.get("entryType") or {}).get("value") == "CREDIT")
        has_debit = any((r.get("entryType") or {}).get("value") == "DEBIT" for r in rows)
        has_credit = any((r.get("entryType") or {}).get("value") == "CREDIT" for r in rows)
        ok = has_debit and has_credit and debit == credit and debit > 0
        print(f"{debit} {credit} {'ok' if ok else 'fail'}")
        return 0 if ok else 1

    print(f"unknown subcommand: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
