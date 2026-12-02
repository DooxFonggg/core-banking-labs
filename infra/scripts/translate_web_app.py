#!/usr/bin/env python3
"""Machine-translate the Mifos X web app translation file.

Usage: python translate_web_app.py <en-US.json> <vi-VN.json>

Translation is intentionally literal (Google Translate); banking terms will
be imperfect. Placeholders like {{params[0].value}} are protected before the
request and restored afterwards so Angular interpolation keeps working.
"""

import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ENDPOINTS = [
    "https://clients5.google.com/translate_a/t",
    "https://translate.googleapis.com/translate_a/single",
]
PLACEHOLDER_RE = re.compile(r"\{\{[^{}]+\}\}")
LETTER_RE = re.compile(r"[A-Za-z]")
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
BATCH_SIZE = 20


def parse_response(payload):
    """Normalise both endpoints' shapes to a list of translated strings."""
    if isinstance(payload, dict):
        payload = payload.get("sentences", [])
    out = []
    for item in payload:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, list):
            if item and isinstance(item[0], str):
                out.append(item[0])
            else:
                out.append("".join(part[0] for part in item if part and part[0]))
    return out


def protect_placeholders(text):
    """Replace {{...}} with [[PHn]] tokens, returning (text, originals)."""
    placeholders = []

    def _swap(match):
        placeholders.append(match.group(0))
        return f"[[PH{len(placeholders) - 1}]]"

    return PLACEHOLDER_RE.sub(_swap, text), placeholders


def restore_placeholders(text, placeholders):
    for index, original in enumerate(placeholders):
        text = text.replace(f"[[PH{index}]]", original)
    return text


def collect_strings(doc):
    """Unique translatable strings, order-preserving."""
    seen, out = set(), []

    def walk(node):
        if isinstance(node, dict):
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
        elif isinstance(node, str) and LETTER_RE.search(node) and node not in seen:
            seen.add(node)
            out.append(node)

    walk(doc)
    return out


def translate_tree(doc, translate):
    """Rebuild the document with every string passed through `translate`."""
    if isinstance(doc, dict):
        return {key: translate_tree(value, translate) for key, value in doc.items()}
    if isinstance(doc, list):
        return [translate_tree(value, translate) for value in doc]
    if isinstance(doc, str) and LETTER_RE.search(doc):
        return translate(doc)
    return doc


def _request_batch(texts):
    """Translate up to BATCH_SIZE strings in one request; returns list[str]."""
    query = urllib.parse.urlencode(
        [("client", "dict-chrome-ex"), ("sl", "en"), ("tl", "vi")]
        + [("q", text) for text in texts]
    )
    request = urllib.request.Request(
        f"{ENDPOINTS[0]}?{query}", headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, context=CTX, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    translated = parse_response(payload)
    if len(translated) != len(texts):
        raise ValueError(f"expected {len(texts)} translations, got {len(translated)}")
    return translated


def _request_single(text):
    query = urllib.parse.urlencode(
        {"client": "gtx", "sl": "en", "tl": "vi", "dt": "t", "q": text}
    )
    request = urllib.request.Request(
        f"{ENDPOINTS[1]}?{query}", headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, context=CTX, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return "".join(segment[0] for segment in payload[0] if segment[0])


def translate_batch(texts, attempts=6):
    last_error = None
    for attempt in range(attempts):
        try:
            return _request_batch(texts)
        except Exception as error:  # noqa: BLE001 - endpoint failures vary
            last_error = error
            time.sleep(min(30, 3 * (attempt + 1)))
    for text in texts:
        for attempt in range(attempts):
            try:
                return [_request_single(text) for text in texts]
            except Exception as error:  # noqa: BLE001
                last_error = error
                time.sleep(min(30, 3 * (attempt + 1)))
    raise last_error


def translate_text(text, attempts=6):
    return translate_batch([text], attempts=attempts)[0]


def load_cache(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    return {}


def save_cache(path, cache):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(cache, handle, ensure_ascii=False)


def build_translation(source, cache, cache_path, batch_size=BATCH_SIZE):
    pending = [text for text in source if text not in cache]
    total = len(pending)
    done = 0
    for start in range(0, total, batch_size):
        chunk = pending[start : start + batch_size]
        translated = translate_batch(chunk)
        for text, value in zip(chunk, translated):
            cache[text] = value
        done += len(chunk)
        save_cache(cache_path, cache)
        print(f"  translated {done}/{total}", flush=True)
    return cache


def main(argv):
    if len(argv) != 3:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2

    source_path, target_path = argv[1], argv[2]
    with open(source_path, encoding="utf-8") as handle:
        source_doc = json.load(handle)

    cache_path = os.path.join(os.path.dirname(source_path), ".translate-cache.json")
    cache = load_cache(cache_path)
    strings = collect_strings(source_doc)
    cached_before = sum(1 for text in strings if text in cache)

    build_translation(strings, cache, cache_path)
    save_cache(cache_path, cache)

    def translate(text):
        protected, placeholders = protect_placeholders(text)
        translated = cache.get(protected, cache.get(text))
        if translated is None:
            translated = translate_text(protected)
        return restore_placeholders(translated, placeholders)

    translated_doc = translate_tree(source_doc, translate)

    with open(target_path, "w", encoding="utf-8") as handle:
        json.dump(translated_doc, handle, ensure_ascii=False, indent=2)

    def count_keys(node):
        if isinstance(node, dict):
            return sum(count_keys(value) for value in node.values())
        if isinstance(node, list):
            return sum(count_keys(value) for value in node)
        return 1

    source_keys = count_keys(source_doc)
    target_keys = count_keys(translated_doc)
    leaked = PLACEHOLDER_RE.findall(json.dumps(translated_doc, ensure_ascii=False))
    empty = 0

    def count_empty(node):
        nonlocal empty
        if isinstance(node, dict):
            for value in node.values():
                count_empty(value)
        elif isinstance(node, list):
            for value in node:
                count_empty(value)
        elif node == "":
            empty += 1

    count_empty(translated_doc)

    print(
        f"translated={len(strings) - cached_before} cached={cached_before} "
        f"placeholders_ok={not leaked} keys_ok={source_keys == target_keys} "
        f"empty={empty} keys={source_keys}"
    )
    return 0 if source_keys == target_keys and empty == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
