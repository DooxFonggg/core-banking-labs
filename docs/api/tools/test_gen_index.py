#!/usr/bin/env python3
"""Completeness gate for appendix A: every operation in the live spec is indexed exactly once.

Run: python3 -m unittest docs/api/tools/test_gen_index.py -v
No third-party dependency: the lab has no pytest and must not require one.
"""
import json
import pathlib
import subprocess
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent.parent.parent
GEN = TOOLS / "gen_index.py"


def run(*args):
    return subprocess.run(
        [sys.executable, str(GEN), *args], capture_output=True, text=True, cwd=ROOT
    )


class AppendIndexTest(unittest.TestCase):
    def test_check_reports_every_operation_once(self):
        out = run("--check")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("971/971 indexed, 0 duplicate, 0 unassigned", out.stdout)

    def test_every_operation_has_a_chapter_and_a_tier(self):
        out = run("--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        rows = json.loads(out.stdout)
        self.assertEqual(len(rows), 971)
        missing = [r for r in rows if not r["chapter"] or not r["tier"]]
        self.assertEqual(missing, [], missing[:5])
        allowed = {"T1", "T2", "T2-template", "T3-mirror", "T3-bulk", "T3-internal"}
        self.assertLessEqual({r["tier"] for r in rows}, allowed)

    def test_check_reads_the_written_file(self):
        # A summary containing a newline used to split four rows in two, and
        # --check only compared spec counts, so it could not notice.
        index = pathlib.Path("docs/api/appendix-a-endpoint-index.md")
        rows = [line for line in index.read_text(encoding="utf-8").splitlines()
                if line.startswith("| ") and line.count("|") == 9
                and line.split("|")[1].strip().isdigit()]
        self.assertEqual(len(rows), 971)

    def test_chapter_totals_match_the_design(self):
        rows = json.loads(run("--json").stdout)
        totals = {}
        for row in rows:
            totals[row["chapter"]] = totals.get(row["chapter"], 0) + 1
        self.assertEqual(
            totals,
            {
                "01": 29, "02": 92, "03": 78, "04": 40, "05": 72,
                "06": 104, "07": 161, "08": 49, "09": 163, "10": 183,
            },
        )


if __name__ == "__main__":
    unittest.main()
