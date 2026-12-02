#!/usr/bin/env python3
"""Smoke checks for the Vietnamese Mifos web-app container.

Verifies the deployed surface, not the repo: env.js values baked at container
start, the served translation files, the SPA entry point, and that the
Fineract instance behind it answers with the lab credentials.

The app derives its locale file name from the first two letters of the
configured language (`vi-VN` -> `vi-VI.json`), so both names must exist.

Usage: python infra/scripts/smoke_web_app_ui.py [--ui URL] [--api URL]
Exit 0 when every check passes.
"""

import argparse
import base64
import json
import ssl
import subprocess
import sys
import urllib.request

TLS = ssl.create_default_context()
TLS.check_hostname = False
TLS.verify_mode = ssl.CERT_NONE

failures = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        failures.append(name)


def get(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, context=TLS, timeout=15) as response:
        return response.status, response.read().decode("utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--container", default="banking-web-app")
    parser.add_argument("--ui", default="http://localhost:4200")
    parser.add_argument("--api", default="https://localhost:8444/fineract-provider/api/v1")
    args = parser.parse_args()

    env_js = subprocess.run(
        ["docker", "exec", args.container, "cat",
         "/usr/share/nginx/html/assets/env.js"],
        capture_output=True, text=True, check=True,
    ).stdout
    for key, expected in [
        ("fineractApiUrl", "https://localhost:8444"),
        ("apiProvider", "/fineract-provider/api"),
        ("apiVersion", "/v1"),
        ("defaultLanguage", "vi-VI"),
        ("supportedLanguages", "vi-VI,en-US"),
    ]:
        check(f"env.js {key}", f"'{expected}'" in env_js, expected)

    status, body = get(f"{args.ui}/")
    check("SPA index served", status == 200 and "<mifosx-web-app>" in body, str(status))

    for name in ("vi-VI.json", "vi-VN.json"):
        status, body = get(f"{args.ui}/assets/translations/{name}")
        check(f"{name} served", status == 200, str(status))

    _, body = get(f"{args.ui}/assets/translations/vi-VI.json")
    translation = json.loads(body)
    check("button translated", translation["labels"]["buttons"]["Submit"] == "Nộp",
          translation["labels"]["buttons"]["Submit"])
    check("language label present", translation["languages"].get("vi-VI") == "Tiếng Việt")
    check("placeholders intact", "{{params[0].value}}" in json.dumps(translation))

    token = base64.b64encode(b"mifos:password").decode()
    status, body = get(f"{args.api}/offices", {
        "Authorization": f"Basic {token}",
        "Fineract-Platform-TenantId": "default",
    })
    check("Fineract /offices reachable", status == 200 and "Head Office" in body)

    print(f"\n{'FAILED: ' + ', '.join(failures) if failures else 'all checks passed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
