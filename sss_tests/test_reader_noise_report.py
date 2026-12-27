"""Reject incomplete or inconsistent evidence before rendering weighted outcomes."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from sss.suites.ascii_school.reader_context_noise import MASS
from tools.residual.reader_context_noise import PINS, ROOT, plot, render, sequence, validate


class ReliabilityReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ROOT/"noise-rtx-12288"
        cls.records = {seed: json.loads((cls.root/f"{seed}.json").read_bytes()) for seed in PINS}

    def test_identity_exact_weights_and_render(self):
        for seed, row in self.records.items():
            self.assertEqual(validate(row), seed)
        self.assertEqual(ElementTree.fromstring(plot(self.records)).tag, "{http://www.w3.org/2000/svg}svg")
        render(self.root)

    def test_recompute_one_from_original_and_common_fault(self):
        for p in ("same", "other"):
            vals = sequence(self.records, p, "independent")
            one = 0
            for record in self.records.values():
                panel = record["panels"][p]
                one += panel["repeat"]["sum"][7]["exact"]
                self.assertEqual(panel["repeat"]["vote"][1], panel["independent"]["sum"][1])
                self.assertEqual(panel["independent"]["sum"][1], panel["common"]["sum"][1])
            self.assertEqual(vals[1], one/MASS)

    def test_missing_a_control_or_a_length(self):
        for condition in ("common", "repeat", "clean", "independent"):
            run = copy.deepcopy(self.records[7612])
            del run["panels"]["other"][condition]["vote"][-1]
            with self.assertRaises(ValueError):
                validate(run)

    def test_not_a_measurement(self):
        for field, v in [("seed", True), ("mass", 78125.0), ("eval_s", float("nan")),
                         ("clean", "0"*64), ("score_queries", 0), ("trials", "missing")]:
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    validate({**self.records[7612], field: v})

    def test_damaged_intersections_weights_and_transitions(self):
        for condition, n, field, delta in [
            ("independent", 2, "ties", 1),
            ("independent", 7, "lost", 1),
            ("independent", 4, "individual", -3*48*MASS),
            ("repeat", 6, "gained", MASS//5),
            ("common", 4, "gain_from_one", MASS//5),
            ("clean", 4, "ties", MASS),
            ("independent", 7, "both", 48*MASS),
        ]:
            with self.subTest(condition=condition, length=n, field=field):
                run = copy.deepcopy(self.records[7613])
                run["panels"]["same"][condition]["sum"][n][field] += delta
                with self.assertRaises(ValueError):
                    validate(run)

    def test_empty_and_partial_replays_do_not_write_reports(self):
        with tempfile.TemporaryDirectory() as path:
            out = Path(path)
            for seed, run in self.records.items():
                with self.assertRaises(ValueError):
                    render(out, False)
                self.assertFalse((out/"README.md").exists())
                (out/f"{seed}.json").write_text(json.dumps(run))
            render(out, False)
            render(out)
            with self.assertRaises(ValueError):
                render(out, False)
            (out/"DETAIL.md").write_text("damaged")
            with self.assertRaises(ValueError):
                render(out)
