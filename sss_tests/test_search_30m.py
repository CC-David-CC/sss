"""Check local study navigation without importing a generator or model."""

import json
from pathlib import Path
import subprocess
import sys
from unittest import TestCase

from tools.residual.search_30m import ROOT, search


def ids(*terms, kind=None):
    return {row["id"] for row in search(terms, kind)}


class StudySearchTests(TestCase):
    def test_reader_measurements_and_plans(self):
        measured = ids("linking", "caller", kind="measurements")
        self.assertTrue({"call-windows", "relabel", "rehearse"} <= measured)
        proposed = ids("linking", kind="protocol")
        self.assertTrue({"keep-plan", "prefer-plan", "recode-plan"} <= proposed)
        self.assertTrue(proposed.isdisjoint(measured))
        self.assertNotIn("keep-plan", ids(kind="measurements"))

    def test_continued_calls_have_separate_protocol_and_measurements(self):
        words = ["linking", "interleaved", "caller", "61440", "73728"]
        for kind, label, report, check in (
            ("protocol", "call-persistence-plan", "SUBSTEPS-INTERLEAVED-EXTENSION.md",
             "reader_interleaved"),
            ("measurements", "call-persistence", "paired/substeps/INTERLEAVED-73728.md",
             "reader_call_persistence"),
        ):
            rows = {r["id"]: r for r in search(words, kind)}
            self.assertIn(label, rows)
            row = rows[label]
            self.assertEqual(row["report"], "docs/residual/reader-transfer/" + report)
            self.assertEqual(row["generator"], "sss/suites/ascii_school/reader_interleaved.py")
            self.assertIn(f"sss_tests/test_{check}.py", row["tests"])
            self.assertTrue((ROOT / row["report"]).is_file())

    def test_distinguish_long_histories(self):
        self.assertTrue({"longer", "row-order"} <= ids("245760", "packet"))
        self.assertIn("coast", ids("adamw", "reset"))
        self.assertIn("rehearse", ids("73728", "withdrawal", "handoff"))
        self.assertNotIn("longer", ids("73728", "withdrawal", "handoff"))

    def test_prompt_and_training_are_independent_reports(self):
        for words in (["2+2"], ["TWO", "plus", "two"]):
            rows = {row["id"]: row for row in search(words, "measurements")}
            self.assertTrue(rows["arithmetic-probe"]["report"].endswith("/ARITHMETIC.md"))
            self.assertTrue(rows["number-mix"]["report"].endswith("/RESULTS.md"))
            self.assertNotEqual(rows["number-mix"]["generator"],
                                rows["arithmetic-probe"]["generator"])

    def test_uses_the_matching_task_source(self):
        for label, path in (
            ("memory-fields", "sss/suites/episodic_memory/field_practice.py"),
            ("engram", "sss_integration/engram_reuse.py"),
            ("rehearse", "sss/suites/ascii_school/reader_rehearse.py"),
        ):
            matches = [row for row in search() if row["id"] == label]
            self.assertEqual([r["generator"] for r in matches], [path])
            self.assertTrue((ROOT / path).is_file())
        self.assertIn("engram", ids("QWEN4", "IQ4_NL"))
        self.assertNotIn("engram", ids("memory", "SQL"))

    def test_terms_are_combined_for_every_row(self):
        words = ["linking", "caller", "73728"]
        listed = list(search(words))
        self.assertTrue(listed)
        self.assertEqual(list(search(iter(words))), listed)
        self.assertEqual(list(search(iter(["no_such_study_314159"]))), [])
        self.assertEqual(list(search(reversed(words))), listed)

    def test_cli_matches_python_outside_training_stack(self):
        source = ROOT / "tools" / "residual" / "search_30m.py"
        args = ["linking", "frozen"]
        proc = subprocess.run(
            [sys.executable, "-IBS", str(source), *args, "--kind", "protocol"],
            check=True, capture_output=True, text=True, timeout=15,
        )
        rows = json.loads(proc.stdout)
        self.assertEqual(rows, list(search(args, "protocol")))
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(set(row), {"id", "kind", "report", "generator", "axes", "tests"})
            self.assertTrue(row["tests"])
            for name in [row["report"], row["generator"], *row["tests"]]:
                self.assertFalse(Path(name).is_absolute())
                self.assertTrue((ROOT / name).resolve().is_relative_to(ROOT))
                self.assertTrue((ROOT / name).is_file())

    def test_late_observations_and_controls(self):
        self.assertIn("late-answers", ids("7311", "6144", "12288"))
        self.assertIn("million-updates", ids("7310", "1032192"))
        self.assertTrue({"long-results", "million-updates", "rebind"} <= ids("7310", "fixed"))
        self.assertTrue({"rebind", "rebind-fresh"} <= ids("7310", "varied"))
        self.assertIn("long", ids("49152", kind="protocol"))
        self.assertNotIn("long", ids("49152", kind="measurements"))

    def test_frozen_operations_and_learning_have_separate_sources(self):
        self.assertTrue({"read-removal", "read-return"} <= ids("read", "removal"))
        self.assertIn("read-again", ids("inferred", "second"))
        self.assertTrue({"overlap", "overlap-fresh"} <= ids("linking", "supplied", "routing"))
        self.assertIn("commands", ids("commands", "routing"))
        self.assertIn("constant", ids("collapse"))
        self.assertIn("ba-diagnostic", ids("handoff", "2304"))

    def test_locating_a_row_and_optimizing_a_reader_are_separate(self):
        results = ids("linking", "second", "row", kind="measurements")
        self.assertTrue({"trace-visibility", "trace-link", "trace-credit"} <= results)
        self.assertIn("trace-credit", ids("gradient", "AdamW", "detached"))
        self.assertIn("ordered-plan", ids("withheld", kind="protocol"))
        self.assertEqual(ids("withheld", "operations", kind="measurements"), {"ordered"})

    def test_paired_updates_and_frozen_callers_have_distinct_reports(self):
        for name in ("keep", "prefer", "recode"):
            with self.subTest(study=name):
                measured = [r for r in search(["linking", "73728", "76800"], "measurements")
                            if r["id"] == name]
                self.assertEqual(len(measured), 1)
                self.assertTrue(measured[0]["report"].endswith("/" + name.upper() + ".md"))
                self.assertEqual(measured[0]["generator"], "sss_integration/reader_" + name + ".py")
                self.assertIn(name + "-plan", ids("linking", kind="protocol"))
                self.assertNotIn(name + "-plan", ids("linking", kind="measurements"))
        self.assertIn("keep", ids("retention", "acquisition"))
        frozen = ids("linking", "caller", "frozen", "76800", kind="measurements")
        self.assertTrue({"prefer", "recode"} <= frozen)
        self.assertNotIn("keep", frozen)
