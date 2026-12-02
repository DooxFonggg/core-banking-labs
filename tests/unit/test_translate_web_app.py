"""Unit tests for the machine-translation helper.

Pure functions only: no network. The network path is exercised once by
running the script against the real translation endpoint.
"""

import json
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "..", "infra", "scripts")
)

from translate_web_app import (  # noqa: E402
    collect_strings,
    parse_response,
    protect_placeholders,
    restore_placeholders,
    translate_tree,
)


class ResponseTests(unittest.TestCase):
    def test_parses_single_and_list_shapes(self):
        self.assertEqual(parse_response(["Nộp"]), ["Nộp"])
        self.assertEqual(parse_response(["Nộp", "Hủy bỏ"]), ["Nộp", "Hủy bỏ"])
        self.assertEqual(
            parse_response([["Tỷ lệ [[PH0]] không hợp lệ", "Nominal rate [[PH0]]"]]),
            ["Tỷ lệ [[PH0]] không hợp lệ"],
        )


class PlaceholderTests(unittest.TestCase):
    def test_protect_replaces_each_placeholder_with_stable_token(self):
        text = "Nominal rate {{params[0].value}} is invalid, see {{other}}"
        protected, placeholders = protect_placeholders(text)
        self.assertEqual(placeholders, ["{{params[0].value}}", "{{other}}"])
        self.assertEqual(
            protected, "Nominal rate [[PH0]] is invalid, see [[PH1]]"
        )

    def test_restore_puts_original_placeholders_back(self):
        restored = restore_placeholders(
            "Tỷ lệ [[PH0]] không hợp lệ, xem [[PH1]]",
            ["{{params[0].value}}", "{{other}}"],
        )
        self.assertEqual(
            restored, "Tỷ lệ {{params[0].value}} không hợp lệ, xem {{other}}"
        )

    def test_text_without_placeholders_round_trips(self):
        protected, placeholders = protect_placeholders("Submit")
        self.assertEqual(placeholders, [])
        self.assertEqual(restore_placeholders(protected, placeholders), "Submit")


class CollectTests(unittest.TestCase):
    def test_collects_nested_values_once_and_skips_non_letters(self):
        doc = {
            "labels": {"buttons": {"Submit": "Submit", "Cancel": "Cancel"}},
            "errors": {"code": "404"},
            "list": ["Submit"],
        }
        self.assertEqual(sorted(collect_strings(doc)), ["Cancel", "Submit"])


class TranslateTreeTests(unittest.TestCase):
    def test_rebuilds_structure_and_translates_only_strings(self):
        doc = {
            "labels": {"buttons": {"Submit": "Submit"}, "count": 3},
            "list": ["Cancel", "12"],
        }
        out = translate_tree(doc, lambda s: f"vi:{s}")
        self.assertEqual(
            out,
            {
                "labels": {"buttons": {"Submit": "vi:Submit"}, "count": 3},
                "list": ["vi:Cancel", "12"],
            },
        )
        json.dumps(out)  # must stay JSON-serialisable



class FallbackTests(unittest.TestCase):
    def test_empty_translation_falls_back_to_source_text(self):
        from translate_web_app import translate_string

        cache = {}
        calls = []

        def translator(text):
            calls.append(text)
            return ""

        result = translate_string("Loan Accounts", cache, translator)
        self.assertEqual(result, "Loan Accounts")
        self.assertEqual(calls, ["Loan Accounts"])

    def test_cached_empty_value_is_retried(self):
        from translate_web_app import translate_string

        cache = {"Loan Accounts": ""}
        result = translate_string("Loan Accounts", cache, lambda text: "Tài khoản vay")
        self.assertEqual(result, "Tài khoản vay")
        self.assertEqual(cache["Loan Accounts"], "Tài khoản vay")


class ValidateTests(unittest.TestCase):
    def test_validate_flags_unrestored_token(self):
        from translate_web_app import validate_document

        report = validate_document(
            {"a": "Rate {{x}} invalid"}, {"a": "Tỷ lệ [[PH0]] không hợp lệ"}
        )
        self.assertFalse(report["placeholders_ok"])

    def test_validate_flags_lost_placeholder(self):
        from translate_web_app import validate_document

        report = validate_document({"a": "Rate {{x}} invalid"}, {"a": "Tỷ lệ không hợp lệ"})
        self.assertFalse(report["placeholders_ok"])

    def test_validate_ok_on_faithful_copy(self):
        from translate_web_app import validate_document

        report = validate_document(
            {"a": "Rate {{x}} invalid", "b": "Submit"},
            {"a": "Tỷ lệ {{x}} không hợp lệ", "b": "Nộp"},
        )
        self.assertTrue(report["placeholders_ok"])
        self.assertTrue(report["keys_ok"])
        self.assertEqual(report["empty"], 0)


class BuildTranslationTests(unittest.TestCase):
    def test_placeholders_are_protected_before_leaving_for_translation(self):
        from translate_web_app import build_translation

        seen = []

        def fake_batch(texts):
            seen.extend(texts)
            return [f"vi:{text}" for text in texts]

        cache = {}
        build_translation(
            ["Rate {{params[0].value}} invalid"], cache, None,
            batch_size=10, translator=fake_batch,
        )
        self.assertEqual(seen, ["Rate [[PH0]] invalid"])
        self.assertEqual(cache["Rate {{params[0].value}} invalid"], "vi:Rate {{params[0].value}} invalid")


if __name__ == "__main__":
    unittest.main()


class LanguageLabelTests(unittest.TestCase):
    def test_adds_both_locale_labels_without_touching_others(self):
        from translate_web_app import ensure_language_labels

        doc = {"languages": {"en-US": "English"}}
        ensure_language_labels(doc)
        self.assertEqual(doc["languages"]["vi-VN"], "Tiếng Việt")
        self.assertEqual(doc["languages"]["vi-VI"], "Tiếng Việt")
        self.assertEqual(doc["languages"]["en-US"], "English")


class BatchFailureTests(unittest.TestCase):
    def test_batch_failure_costs_one_attempt_per_batch_not_per_string(self):
        import translate_web_app as module

        batch_calls, single_calls = [], []

        def boom_batch(texts):
            batch_calls.append(list(texts))
            raise OSError("429")

        def boom_single(text):
            single_calls.append(text)
            raise OSError("429")

        originals = (module._request_batch, module._request_single, module.time.sleep)
        module._request_batch, module._request_single = boom_batch, boom_single
        module.time.sleep = lambda seconds: None
        try:
            result = module.translate_batch(["a", "b", "c"], attempts=2)
        finally:
            module._request_batch, module._request_single, module.time.sleep = originals
        self.assertEqual(result, [None, None, None])
        self.assertEqual(len(batch_calls), 2)
        self.assertEqual(single_calls, ["a", "a", "b", "b", "c", "c"])


class WriteTests(unittest.TestCase):
    def test_write_json_replaces_atomically_and_leaves_no_tmp(self):
        import json
        import os
        import tempfile
        from translate_web_app import write_json

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "vi-VN.json")
            write_json(path, {"a": "Nộp"})
            self.assertEqual(json.load(open(path, encoding="utf-8")), {"a": "Nộp"})
            self.assertFalse(os.path.exists(path + ".tmp"))


class TermTests(unittest.TestCase):
    def test_product_names_survive_translation(self):
        from translate_web_app import protect_terms, restore_terms

        protected, terms = protect_terms("Fineract 1.17.0 by Mifos X")
        self.assertEqual(terms, ["Fineract", "Mifos X"])
        self.assertEqual(protected, "[[TM0]] 1.17.0 by [[TM1]]")

    def test_restore_terms_puts_names_back(self):
        from translate_web_app import restore_terms

        self.assertEqual(
            restore_terms("[[TM0]] 1.17.0 bởi [[TM1]]", ["Fineract", "Mifos X"]),
            "Fineract 1.17.0 bởi Mifos X",
        )

    def test_product_name_alone_is_returned_unchanged(self):
        from translate_web_app import translate_string

        cache, seen = {}, []

        def translator(text):
            seen.append(text)
            return text

        result = translate_string("Fineract", cache, translator)
        self.assertEqual(result, "Fineract")
        self.assertEqual(seen, ["[[TM0]]"])


class OverrideTests(unittest.TestCase):
    def test_known_bad_single_word_is_overridden(self):
        from translate_web_app import translate_string

        cache = {}
        result = translate_string("by", cache, lambda text: "qua")
        self.assertEqual(result, "bởi")
        self.assertEqual(cache["by"], "bởi")
