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
import os
import re
import ssl
import subprocess
import sys
import urllib.request

TLS = ssl.create_default_context()
TLS.check_hostname = False
TLS.verify_mode = ssl.CERT_NONE  # localhost uses a self-signed lab cert

failures = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        failures.append(name)


def get(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, context=TLS, timeout=15) as response:
        return response.status, response.read().decode("utf-8")


def env_value(env_js, key):
    match = re.search(rf"\['{key}'\] = '([^']*)'", env_js)
    return match.group(1) if match else None


def placeholders(text):
    return sorted(re.findall(r"\{\{[^}]+\}\}", text))


def flatten(node, path="", out=None):
    out = {} if out is None else out
    if isinstance(node, dict):
        for key, value in node.items():
            flatten(value, f"{path}.{key}" if path else key, out)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            flatten(value, f"{path}[{index}]", out)
    else:
        out[path] = node
    return out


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
        actual = env_value(env_js, key)
        check(f"env.js {key}", actual == expected, f"{actual!r}")

    status, body = get(f"{args.ui}/")
    check("SPA index served", status == 200 and "<mifosx-web-app>" in body, str(status))

    status, bundle = get(f"{args.ui}/")
    scripts = re.findall(r'src="(main\.[^"]+\.js)"', bundle)
    check("main bundle referenced", bool(scripts), str(scripts))
    if scripts:
        status, _ = get(f"{args.ui}/{scripts[0]}")
        check("main bundle served", status == 200, str(status))

    translations = {}
    for name in ("vi-VI.json", "vi-VN.json"):
        status, body = get(f"{args.ui}/assets/translations/{name}")
        try:
            translations[name] = json.loads(body)
        except json.JSONDecodeError:
            translations[name] = None
        check(f"{name} served", status == 200 and translations[name] is not None,
              str(status))

    _, en_body = get(f"{args.ui}/assets/translations/en-US.json")
    en_flat = flatten(json.loads(en_body))
    for name, translation in translations.items():
        if translation is None:
            continue
        flat = flatten(translation)
        check(f"{name} translated",
              flat.get("labels.buttons.Submit") not in (None, "Submit"),
              str(flat.get("labels.buttons.Submit")))
        check(f"{name} language label",
              translation.get("languages", {}).get(name.split(".")[0]) == "Tiếng Việt")
        broken = [
            key for key, value in en_flat.items()
            if isinstance(value, str)
            and placeholders(value) != placeholders(str(flat.get(key, "")))
        ]
        check(f"{name} placeholders match en-US", not broken, str(broken[:3]))

    user = os.environ.get("FINERACT_API_USER", "mifos")
    password = os.environ.get("FINERACT_API_PASSWORD", "password")
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    status, body = get(f"{args.api}/offices", {
        "Authorization": f"Basic {token}",
        "Fineract-Platform-TenantId": "default",
    })
    check("Fineract /offices reachable", status == 200 and "Head Office" in body)

    print(f"\n{'FAILED: ' + ', '.join(failures) if failures else 'all checks passed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
