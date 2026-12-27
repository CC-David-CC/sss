"""Reproduce all registered first-block arms and reject mismatched starts."""

from copy import deepcopy
import json
import unittest

from tools.residual.reader_substeps_order_prefix import ROOT, SEEDS, align, blocks, report
from tools.residual.reader_substeps_order_cost import name


class PrefixComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(stem):
            return json.loads((ROOT / (stem+".json")).read_bytes())

        cls.old = {s: load(f"public-{s}-packet-staged") for s in SEEDS}
        cls.new = {b: load(name(b)) for b in blocks()[:2]}
        cls.clocks = load("order-cost-12288")

    def test_fixed_report(self):
        text = (ROOT/"ORDER-12288.md").read_text(encoding="utf-8")
        tables = report(self.clocks)
        self.assertEqual(len(tables["curves"].splitlines()), 2+5*12)
        self.assertIn("|7613|7612|12288|1521|1141|1097|1093|", tables["curves"].splitlines())
        for key, value in tables.items():
            with self.subTest(table=key):
                self.assertIn(value, text)

    def test_held_weight_and_held_stream(self):
        runs = align(self.old, self.new)
        self.assertEqual(set(runs), {(7612, 7612), (7613, 7613), (7614, 7614), (7613, 7612), (7614, 7612)})
        b = blocks()[0]
        for key in ("initial", "order", "panels"):
            broken = deepcopy(self.new[b])
            broken["design"][key] = "0"*64
            with self.subTest(key), self.assertRaisesRegex(ValueError, "Different initial"):
                align(self.old, {**self.new, b: broken})
        broken = deepcopy(self.new[b])
        broken["rows"][0]["scores"] = {}
        with self.assertRaisesRegex(ValueError, "Different initial"):
            align(self.old, {**self.new, b: broken})
