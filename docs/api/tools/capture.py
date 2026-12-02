#!/usr/bin/env python3
"""Run a chapter's API scenario against the live stack and store real responses.

    python3 docs/api/tools/capture.py 03            # run scenario, store raw responses
    python3 docs/api/tools/capture.py 03 --verify   # read-only entries must still answer

Each entry of `tools/scenarios/<chapter>.json`:

    {"name": "client-create", "method": "POST", "path": "/v1/clients",
     "body": {...}, "once": true, "expect": 200}

`once` means "this operation changes state, never replay it": the stored raw
file is reused, so a second run cannot approve the same loan twice.
`verify` marks read-only entries that every run must re-check.

Raw files hold the real answer, including failures:

    {"status": 400, "body": {...}, "url": "..."}
"""
import argparse
import base64
import json
import pathlib
import ssl
import sys
import time
import urllib.error
import urllib.request

TOOLS = pathlib.Path(__file__).resolve().parent
API_DIR = TOOLS.parent
RAW = API_DIR / "raw"

USER = "mifos"
PASSWORD = "password"
TENANT = "default"


def env(name, default):
    for line in (API_DIR.parent.parent / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    return default


PORT = env("FINERACT_HTTPS_PORT", "8444")
ROOT = f"https://localhost:{PORT}/fineract-provider"
BASE = ROOT + "/api/v1"

TLS = ssl.create_default_context()
TLS.check_hostname = False
TLS.verify_mode = ssl.CERT_NONE


def call(method, path, body=None, timeout=30, omit=None):
    # Scenario paths come straight from the OpenAPI spec, which spells the version
    # (`/v1/clients`, `/v2/search`); BASE already carries `/api/v1`.
    url = (ROOT + "/api" + path) if path.startswith(("/v1/", "/v2/")) else BASE + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    token = base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
    headers = {
        "Authorization": f"Basic {token}",
        "Fineract-Platform-TenantId": TENANT,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    for name in omit or []:
        headers.pop(name, None)
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, context=TLS, timeout=timeout) as response:
            text = response.read().decode("utf-8")
            status = response.status
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8")
        status = error.code
    except Exception as error:  # noqa: BLE001 - reported verbatim, never hidden
        return 0, {"error": f"{type(error).__name__}: {error}"}
    try:
        return status, json.loads(text) if text.strip() else None
    except json.JSONDecodeError:
        return status, {"raw": text}


SEED = RAW / "seed.json"


def seed():
    """Ids created by `core-flow.sh`; scenarios reference them as `$seed.clientA`."""
    if not SEED.exists():
        return {}
    return json.loads(SEED.read_text(encoding="utf-8"))


def substitute(value, values, run=None):
    if isinstance(value, str):
        for key, replacement in sorted(values.items(), key=lambda item: -len(item[0])):
            value = value.replace("$seed." + key, str(replacement))
        for key, replacement in sorted((run or {}).items(), key=lambda item: -len(item[0])):
            value = value.replace("$run." + key, str(replacement))
        if run and "ts" in run:
            value = value.replace("$ts", str(run["ts"]))
        return value
    if isinstance(value, list):
        return [substitute(item, values, run) for item in value]
    if isinstance(value, dict):
        return {key: substitute(item, values, run) for key, item in value.items()}
    return value


def load_scenario(chapter):
    path = TOOLS / "scenarios" / f"{chapter}.json"
    if not path.exists():
        sys.exit(f"missing scenario {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def restore_run(out_dir, entries, run):
    """Rebuild `$run.*` values from the captures already on disk.

    The run file is git-ignored bookkeeping (ids change on every reset); the
    answers themselves are committed, so a fresh clone can still resolve
    `$run.userId` without replaying the writes that produced it.
    """
    for entry in entries:
        key = entry.get("save")
        if not key or key in run:
            continue
        for path in sorted(out_dir.glob(f"*-{entry['name']}.json")):
            payload = json.loads(path.read_text(encoding="utf-8")).get("body")
            if not isinstance(payload, dict):
                continue
            wanted = entry.get("saveField")
            for field in [wanted] if wanted else [
                    "resourceId", "clientId", "loanId", "savingsId", "accountId",
                    "officeId", "subResourceId"]:
                if field and field in payload:
                    run[key] = payload[field]
                    break
            break
    return run


def prune(out_dir, entries):
    """Keep one raw file per entry: the one at the entry's current index.

    Running a scenario after editing it renumbers entries, so an older file can
    linger under the same name at a different index and `fill.py` would pick the
    wrong one. Deleting the strays makes the stored response the current one.
    """
    wanted = {f"{index:02d}-{entry['name']}.json" for index, entry in enumerate(entries, 1)}
    removed = []
    for path in out_dir.glob("*.json"):
        if path.name.startswith("."):
            continue
        if path.name not in wanted:
            path.unlink()
            removed.append(path.name)
    return removed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("chapter")
    parser.add_argument("--verify", action="store_true",
                        help="re-check read-only entries only")
    parser.add_argument("--force", action="store_true", help="replay once entries too")
    parser.add_argument("--prune", action="store_true", help="only drop strays left by earlier runs")
    args = parser.parse_args()

    values = seed()
    out_dir = RAW / args.chapter
    out_dir.mkdir(parents=True, exist_ok=True)
    run_file = out_dir / ".run.json"
    run = json.loads(run_file.read_text(encoding="utf-8")) if run_file.exists() else {}
    scenario = load_scenario(args.chapter)
    run = restore_run(out_dir, scenario, run)
    if "ts" not in run:
        run["ts"] = int(time.time()) % 100000
        run_file.write_text(json.dumps(run, indent=2), encoding="utf-8")
    strays = prune(out_dir, scenario)
    if strays:
        print(f"pruned {len(strays)} stale capture(s): {', '.join(sorted(strays)[:5])}")
    if args.prune:
        return 0

    failures = 0
    # Verify is a gate, not a capture: it must not touch raw/, and it must not
    # renumber entries (filtering before enumerate() wrote wrong indices).
    checked = [(index, entry) for index, entry in enumerate(scenario, 1) if entry.get("verify")]
    for index, entry in (checked if args.verify else enumerate(scenario, 1)):
        target = out_dir / f"{index:02d}-{entry['name']}.json"
        if args.verify:
            resolved = substitute(entry, values, run)
            status, body = call(resolved["method"], resolved["path"], resolved.get("body"))
            expected = entry.get("expect", 200)
            ok = status == expected
            print(f"{'ok  ' if ok else 'FAIL'}  {entry['method']:6} {entry['path']} -> {status}")
            if not ok:
                failures += 1
            for key in entry.get("keys", []):
                if not isinstance(body, dict) or key not in body:
                    print(f"      missing key {key!r}")
                    failures += 1
            continue
        if entry.get("once") and target.exists() and not args.force:
            print(f"skip  {entry['name']} (already captured)")
            continue
        resolved = substitute(entry, values, run)
        omit = ["Fineract-Platform-TenantId"] if resolved.get("headerOverride") == "none" else None
        status, body = call(resolved["method"], resolved["path"], resolved.get("body"), omit=omit)
        if resolved.get("save") and isinstance(body, dict):
            wanted = resolved.get("saveField")
            sources = [wanted] if wanted else [
                "resourceId", "clientId", "loanId", "savingsId", "accountId", "officeId", "subResourceId"]
            for source in sources:
                if source and source in body:
                    run[resolved["save"]] = body[source]
                    break
            run_file.write_text(json.dumps(run, indent=2), encoding="utf-8")
        target.write_text(json.dumps({"status": status, "body": body,
                                      "url": (ROOT + "/api" + resolved["path"]) if resolved["path"].startswith(("/v1/", "/v2/")) else (BASE + resolved["path"])},
                                     ensure_ascii=False, indent=2), encoding="utf-8")
        expected = entry.get("expect", 200)
        ok = status == expected
        print(f"{'ok  ' if ok else 'FAIL'}  {resolved['method']:6} {resolved['path']} -> {status}")
    print(f"\n{len(checked) if args.verify else len(scenario)} entries, {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
