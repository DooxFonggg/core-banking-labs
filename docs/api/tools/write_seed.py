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


def earliest(path, field="id"):
    """The first entity `core-flow.sh` created.

    Not the newest: running a chapter scenario creates its own account/loan, and
    seed.json must keep pointing at the seeded ones the chapters describe.
    """
    status, body = call("GET", path)
    if status != 200:
        sys.exit(f"GET {path} -> {status}")
    items = body if isinstance(body, list) else body.get("pageItems", [])
    return min(items, key=lambda item: item[field]) if items else {}


def from_captures():
    """Ids the committed captures actually reference.

    The scenarios use `$seed.*` and the chapters print the ids from the same
    captures, so seed.json is derived from raw/ — not from "the newest entity",
    which drifts every time a chapter creates one of its own.
    """
    import re

    def id_in(chapter, name, pattern):
        for path in sorted((RAW / chapter).glob(f"*-{name}.json")):
            payload = json.loads(path.read_text(encoding="utf-8"))
            match = re.search(pattern, payload.get("url", ""))
            if match:
                return int(match.group(1))
        return None

    return (id_in("06", "savings-read", r"/savingsaccounts/(\d+)"),
            id_in("07", "loan-read", r"/loans/(\d+)"),
            id_in("03", "client-read", r"/clients/(\d+)"))


def gl_code(code):
    status, body = call("GET", "/glaccounts")
    if status != 200:
        sys.exit(f"GET /glaccounts -> {status}")
    for account in body:
        if account["glCode"] == code:
            return account["id"]
    sys.exit(f"GL account {code} not found — run core-flow.sh first")


def main():
    savings, loan, client = from_captures()
    if not all((savings, loan, client)):
        sys.exit("captures are missing savings/loan/client reads — run capture.py 06 07 03 first")
    # Owners of the seeded account and loan: the chapters describe those clients.
    _, savings_detail = call("GET", f"/savingsaccounts/{savings}")
    _, loan_detail = call("GET", f"/loans/{loan}")
    seed = {
        "clientA": (savings_detail or {}).get("clientId", client),
        "clientB": (loan_detail or {}).get("clientId", client),
        "savings": savings,
        "loan": loan,
        "loanProduct": earliest("/loanproducts")["id"],
        "glCash": gl_code("1001"),
        "glLoan": gl_code("1101"),
        "glSavings": gl_code("2001"),
        "glInterestInc": gl_code("4001"),
        "glInterestExp": gl_code("5001"),
    }
    _, detail = call("GET", f"/savingsaccounts/{savings}?associations=transactions")
    transactions = (detail or {}).get("transactions") or []
    seed["savingsTransaction"] = min(t["id"] for t in transactions) if transactions else 0
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "seed.json").write_text(json.dumps(seed, indent=2), encoding="utf-8")
    print(json.dumps(seed, indent=2))


if __name__ == "__main__":
    main()
