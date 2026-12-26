from dataclasses import replace
import unittest

from sss.suites.ascii_school.reader_chain import DEPTHS, assess, calls, reference
from sss.suites.ascii_school.structured_teaching import panels


class Reuse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panels()["validation"]
        cls.items = calls(cls.data)
        cls.truth = reference(cls.items)

    def test_oracle_and_wrong_boundaries(self):
        self.assertEqual(len(self.items), 2304)
        results = assess(self.items, self.truth, self.truth, self.truth)
        self.assertEqual(tuple(z["depth"] for z in results), DEPTHS)
        for r in results:
            self.assertEqual(r["strict_path"], 576)
            self.assertEqual(r["first_error"], [0]*r["depth"])
            self.assertEqual(r["change"], dict(low=0, high=0, delta=0))
            self.assertEqual(sum(x["n"] for x in r["order"].values()), 288)
            for kind, v in r["order"].items():
                self.assertEqual(v["flips"], v["n"] if kind == "different" else 0)
            for key, control in r["controls"].items():
                self.assertEqual(control["strict"], 576 if key in ("solver", "native", "teacher", "helper") else 0)
                if key in ("shift", "shuffle"):
                    self.assertEqual(control["exact"], 0)
            self.assertEqual(r["free"]["edits"]["order"]["flips"], 0)
            self.assertEqual(r["free"]["edits"]["relation"]["both"], 576)

    def test_invalid_stays_failed_and_no_partial_credit(self):
        bad = {k: None for k in self.items}
        for r in assess(self.items, bad, self.truth, self.truth):
            self.assertEqual(r["malformed"], 576)
            self.assertEqual(r["first_error"][0], 576)
            self.assertEqual(r["free"]["strict"], 0)
            if r["depth"] > 1:
                self.assertEqual(r["controls"]["teacher"]["strict"], 0)
        bad.pop(next(iter(bad)))
        with self.assertRaises(ValueError):
            assess(self.items, bad, self.truth, self.truth)

    def test_invalid_order(self):
        broken = [dict(group) for group in self.data]
        item = broken[0]["order"]
        broken[0]["order"] = replace(item, rows=tuple(reversed(item.rows[:-1])))
        with self.assertRaises(ValueError):
            calls(broken)
