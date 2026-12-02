#!/usr/bin/env python3
"""Machine-translate the Mifos X web app translation file.

Usage: python translate_web_app.py <en-US.json> <vi-VN.json>

Translation is intentionally literal (Google Translate); banking terms will
be imperfect. Placeholders like {{params[0].value}} are protected before the
request and restored before the value is cached or written, so Angular
interpolation keeps working.

The web app derives its locale file from the language's first two letters
(`vi-VN` -> `vi-VI.json`), so both files are written.
"""

import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ENDPOINTS = [
    "https://clients5.google.com/translate_a/t",
    "https://translate.googleapis.com/translate_a/single",
]
PLACEHOLDER_RE = re.compile(r"\{\{[^{}]+\}\}")
LETTER_RE = re.compile(r"[A-Za-z]")
TLS = ssl.create_default_context()
BATCH_SIZE = 20
FALLBACK_LABELS = {"vi-VN": "Tiếng Việt", "vi-VI": "Tiếng Việt"}
# Literal single words Google gets wrong in context ("by" -> "qua", not "bởi").
OVERRIDES = {"by": "bởi"}
# Product names must not be translated: Google renders "Fineract" as "Tinh tế".
PROTECTED_TERMS = ("Mifos X", "Fineract", "Mifos")
TERM_RE = re.compile("|".join(re.escape(term) for term in
                             sorted(PROTECTED_TERMS, key=len, reverse=True)))


def parse_response(payload):
    """Normalise both endpoints' shapes to a list of translated strings."""
    if isinstance(payload, dict):
        payload = payload.get("sentences", [])
    out = []
    for item in payload:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict) and isinstance(item.get("trans"), str):
            out.append(item["trans"])
        elif isinstance(item, list):
            if item and isinstance(item[0], str):
                out.append(item[0])
            else:
                out.append("".join(part[0] for part in item if part and part[0]))
    return out


def protect_terms(text):
    """Swap product names for [[TMn]] tokens, returning (text, terms)."""
    terms = []

    def _swap(match):
        terms.append(match.group(0))
        return f"[[TM{len(terms) - 1}]]"

    return TERM_RE.sub(_swap, text), terms


def restore_terms(text, terms):
    for index, original in enumerate(terms):
        text = text.replace(f"[[TM{index}]]", original)
    return text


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
    with urllib.request.urlopen(request, context=TLS, timeout=60) as response:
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
    with urllib.request.urlopen(request, context=TLS, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    segments = payload[0] if isinstance(payload, list) and payload else []
    return "".join(
        segment[0]
        for segment in segments
        if isinstance(segment, list) and segment and isinstance(segment[0], str)
    )


def _retry_after(error):
    header = getattr(error, "headers", None)
    value = header.get("Retry-After") if header else None
    try:
        return min(60, max(1, int(value)))
    except (TypeError, ValueError):
        return None


def translate_batch(texts, attempts=6):
    """Translate a batch; failed items come back as None.

    One batch request per attempt, then a single per-string pass. A dead
    endpoint therefore costs `attempts` batch calls plus one call per string,
    not `attempts` calls per string.
    """
    for attempt in range(attempts):
        try:
            return _request_batch(texts)
        except Exception as error:  # noqa: BLE001 - endpoint failures vary
            pause = _retry_after(error) or min(30, 3 * (attempt + 1))
            time.sleep(pause)

    results = []
    for text in texts:
        value = None
        for attempt in range(attempts):
            try:
                value = _request_single(text)
                break
            except Exception as error:  # noqa: BLE001
                pause = _retry_after(error) or min(30, 3 * (attempt + 1))
                time.sleep(pause)
        results.append(value)
    return results


def translate_text(text, attempts=6):
    return translate_batch([text], attempts=attempts)[0]


def translate_string(text, cache, translator):
    """Translate one string; cache and return it with tokens restored."""
    cached = cache.get(text)
    if cached and cached.strip():
        return cached

    if text in OVERRIDES:
        cache[text] = OVERRIDES[text]
        return OVERRIDES[text]

    term_safe, terms = protect_terms(text)
    protected, placeholders = protect_placeholders(term_safe)
    translated = translator(protected)
    if not translated or not translated.strip():
        translated = protected
    final = restore_terms(restore_placeholders(translated, placeholders), terms)
    cache[text] = final
    return final


def _flatten(node, path="", out=None):
    out = {} if out is None else out
    if isinstance(node, dict):
        for key, value in node.items():
            _flatten(value, f"{path}.{key}" if path else key, out)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            _flatten(value, f"{path}[{index}]", out)
    else:
        out[path] = node
    return out


def validate_document(source, target):
    """Structural checks that must hold before the file ships."""
    source_flat = _flatten(source)
    target_flat = _flatten(target)
    placeholders_ok = True
    empty = 0

    for key, source_value in source_flat.items():
        target_value = target_flat.get(key)
        if target_value is None:
            placeholders_ok = False
            continue
        if isinstance(target_value, str) and "[[PH" in target_value:
            placeholders_ok = False
        source_ph = sorted(PLACEHOLDER_RE.findall(str(source_value)))
        target_ph = sorted(PLACEHOLDER_RE.findall(str(target_value)))
        if source_ph != target_ph:
            placeholders_ok = False
        if isinstance(source_value, str) and source_value.strip() and (
            not isinstance(target_value, str) or not target_value.strip()
        ):
            empty += 1

    return {
        "keys_ok": source_flat.keys() == target_flat.keys(),
        "placeholders_ok": placeholders_ok,
        "empty": empty,
        "keys": len(source_flat),
    }


def ensure_language_labels(doc):
    """The source file has no Vietnamese entry; the selector needs one."""
    languages = doc.setdefault("languages", {})
    for code, label in FALLBACK_LABELS.items():
        languages.setdefault(code, label)
    return doc


def write_json(path, doc):
    """Write through a temp file so a crash never leaves a truncated file."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(doc, handle, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def load_cache(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    return {}


def save_cache(path, cache):
    if path:
        write_json(path, cache)


def build_translation(
    source, cache, cache_path, batch_size=BATCH_SIZE, translator=None
):
    """Fill `cache` with finished translations (placeholders already restored)."""
    translator = translator or translate_batch
    for text in source:
        if text in OVERRIDES and not cache.get(text, "").strip():
            cache[text] = OVERRIDES[text]
    pending = [text for text in source if not cache.get(text, "").strip()]
    total = len(pending)
    done = 0
    for start in range(0, total, batch_size):
        chunk = pending[start : start + batch_size]
        prepared = []
        for text in chunk:
            term_safe, terms = protect_terms(text)
            protected, placeholders = protect_placeholders(term_safe)
            prepared.append((protected, placeholders, terms))
        translated = translator([item[0] for item in prepared])
        for index, (text, (protected, placeholders, terms)) in enumerate(
            zip(chunk, prepared)
        ):
            value = translated[index] if index < len(translated) else None
            if not value or not value.strip():
                value = protected
            cache[text] = restore_terms(
                restore_placeholders(value, placeholders), terms
            )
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
    # Entries cached before product names were protected keep the mistranslation
    # ("Fineract" -> "Tinh tế"), so drop just those and translate them again.
    for key in [key for key in cache if TERM_RE.search(key) or key in OVERRIDES]:
        del cache[key]
    strings = collect_strings(source_doc)
    cached_before = sum(1 for text in strings if cache.get(text, "").strip())

    build_translation(strings, cache, cache_path)
    save_cache(cache_path, cache)

    translated_doc = translate_tree(
        source_doc, lambda text: translate_string(text, cache, translate_text)
    )

    # Validate against the source shape first: the Vietnamese label entries
    # added below are extra keys by design and would fail the key comparison.
    report = validate_document(source_doc, translated_doc)
    fell_back = sum(
        1
        for text in strings
        if cache.get(text, "").strip() == text
    )
    print(
        f"translated={len(strings) - cached_before} cached={cached_before} "
        f"fallback={fell_back} placeholders_ok={report['placeholders_ok']} "
        f"keys_ok={report['keys_ok']} empty={report['empty']} keys={report['keys']}"
    )
    if not (report["keys_ok"] and report["placeholders_ok"] and report["empty"] == 0):
        print("refusing to write: validation failed", file=sys.stderr)
        return 1

    ensure_language_labels(translated_doc)
    write_json(target_path, translated_doc)
    if os.path.basename(target_path) == "vi-VN.json":
        write_json(os.path.join(os.path.dirname(target_path), "vi-VI.json"),
                   translated_doc)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
