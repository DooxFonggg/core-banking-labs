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


if __name__ == "__main__":
    unittest.main()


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
