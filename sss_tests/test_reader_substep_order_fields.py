"""Check all five field histories, including links to the single-read checkpoints."""

from copy import deepcopy
import json
import unittest

from tools.residual.reader_substeps_order_cost import name
from tools.residual.reader_substeps_order_fields import ROOT, blocks, histories, load, report


class FieldOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = load()
        cls.runs = {b: json.loads((ROOT/(name(b)+".json")).read_bytes()) for b in blocks()[:4]}
        cls.costs = json.loads((ROOT/"order-cost-24576.json").read_bytes())

    def test_registered_comparisons(self):
        runs = histories(self.original, self.runs)
        self.assertEqual(set(runs), {(7612, 7612), (7613, 7613), (7614, 7614), (7613, 7612), (7614, 7612)})
        for init in (7613, 7614):
            common = runs[init, 7612]["design"]
            own = runs[init, init]["design"]
            self.assertEqual(common["initial"], own["initial"])
            self.assertEqual(common["order"], runs[7612, 7612]["design"]["order"])
            self.assertNotEqual(common["order"], own["order"])
            self.assertNotEqual(common["parent"], own["parent"])

    def test_broken_references(self):
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            histories(self.original, dict(list(self.runs.items())[:-1]))
        with self.assertRaisesRegex(ValueError, "Changed field"):
            histories({**self.original, 7612: self.original[7613]}, self.runs)
        b = blocks()[2]
        for k in ("initial", "order", "boundary", "parent"):
            wrong = deepcopy(self.runs[b])
            wrong["design"][k] = "a"*64
            with self.subTest(k=k), self.assertRaisesRegex(ValueError, "Different stream"):
                histories(self.original, {**self.runs, b: wrong})
        changed = deepcopy(self.costs)
        changed[0]["wall_ns"] += 1
        with self.assertRaisesRegex(ValueError, "Changed prefix clock"):
            report(changed)

    def test_tables(self):
        text = (ROOT/"ORDER-24576.md").read_text(encoding="utf-8")
        tables = report(self.costs)
        self.assertEqual(len(tables["curves"].splitlines()), 2+5*4)
        self.assertIn("|7613|7613|fresh|1072|1072|1069|1055|0|0|1055|", tables["selection"].splitlines())
        for k, value in tables.items():
            with self.subTest(key=k):
                self.assertIn(value, text)
