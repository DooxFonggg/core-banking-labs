#!/usr/bin/env python3
"""Record the ids `core-flow.sh` created, so scenarios can reference them.

    python3 docs/api/tools/write_seed.py

Writes docs/api/raw/seed.json with clientA, clientB, savings, loan, loanProduct
and the GL account ids used by the chart of accounts.
"""
import json
import pathlib
import ssl
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from capture import BASE, TLS, call  # noqa: E402

RAW = pathlib.Path(__file__).resolve().parent.parent / "raw"


def newest(path, field="id"):
    status, body = call("GET", path)
    if status != 200:
        sys.exit(f"GET {path} -> {status}")
    items = body if isinstance(body, list) else body.get("pageItems", [])
    return max(items, key=lambda item: item[field]) if items else {}


def gl_code(code):
    status, body = call("GET", "/glaccounts")
    if status != 200:
        sys.exit(f"GET /glaccounts -> {status}")
    for account in body:
        if account["glCode"] == code:
            return account["id"]
    sys.exit(f"GL account {code} not found — run core-flow.sh first")


def main():
    _, listing = call("GET", "/clients?limit=100&orderBy=id&sortOrder=DESC")
    people = listing.get("pageItems", []) if isinstance(listing, dict) else listing
    def pick(marker):
        matches = [c for c in people if marker in c.get("displayName", "")]
        if not matches:
            sys.exit(f"no client named {marker!r} — run core-flow.sh first")
        return max(matches, key=lambda c: c["id"])
    client_a, client_b = pick("Customer A"), pick("Customer B")
    savings = newest("/savingsaccounts?limit=50&orderBy=id&sortOrder=DESC")
    loan = newest("/loans?limit=50&orderBy=id&sortOrder=DESC")
    product = newest("/loanproducts")
    _, detail = call("GET", f"/savingsaccounts/{savings['id']}?associations=transactions")
    transactions = (detail or {}).get("transactions") or []
    seed = {
        "clientA": client_a["id"],
        "clientB": client_b["id"],
        "savings": savings["id"],
        "savingsTransaction": max(t["id"] for t in transactions) if transactions else 0,
        "loan": loan["id"],
        "loanProduct": product["id"],
        "glCash": gl_code("1001"),
        "glLoan": gl_code("1101"),
        "glSavings": gl_code("2001"),
        "glInterestInc": gl_code("4001"),
        "glInterestExp": gl_code("5001"),
    }
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "seed.json").write_text(json.dumps(seed, indent=2), encoding="utf-8")
    print(json.dumps(seed, indent=2))


if __name__ == "__main__":
    main()
