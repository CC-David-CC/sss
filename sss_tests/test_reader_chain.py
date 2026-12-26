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


class FrozenChains(unittest.TestCase):
    def test_first_three(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_chain import audit

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/chain1.jsonl"
        self.assertEqual(file_sha256(path), "d293e661dc8d0a9c748db71532bd88799688870b324014e9d2e7f5e43be18672")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs, 1)
        self.assertEqual([[p["strict_path"] for p in run["rows"]] for run in runs],
                         [[576]*5, [0]*5, [0]*5])
        r = runs[0]["rows"][1]
        self.assertEqual(r["controls"]["native"]["strict"], 7)
        self.assertEqual(r["order"]["different"], dict(n=267, both=267, flips=267))
        r["order"]["equal"]["flips"] = 1
        with self.assertRaisesRegex(ValueError, "order outcomes"):
            audit(runs, 1)

    def test_second_three(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_chain import audit

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/chain2.jsonl"
        self.assertEqual(file_sha256(path), "93a79f1a23832ff1ac6452ba99751065c77113692c2685bbe09f1c776f3e11f7")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs, 2)
        self.assertTrue(all(not r["strict_path"] for run in runs for r in run["rows"]))
        self.assertEqual([r["rows"][1]["recovered"] for r in runs], [47, 42, 44])
        self.assertEqual(runs[2]["rows"][2]["teacher_effect"], dict(delta=1, low=0, high=3))
        runs[0]["model"] = runs[1]["model"]
        with self.assertRaisesRegex(ValueError, "Wrong endpoint"):
            audit(runs, 2)

    def test_third_three(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_chain import audit

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/chain3.jsonl"
        self.assertEqual(file_sha256(path), "e98d3e1aa30357fdbc303360da2f62ab5df4553d63c7d45e91a2bd2397b596d1")
        runs = list(map(json.loads, path.read_bytes().splitlines()))
        audit(runs, 3)
        self.assertTrue(all(not r["strict_path"] for run in runs for r in run["rows"]))
        self.assertEqual([r["rows"][1]["recovered"] for r in runs], [42, 43, 45])
        self.assertEqual(runs[1]["rows"][-1]["teacher_effect"], dict(delta=2, low=0, high=5))
        self.assertEqual(runs[0]["one"]["stages"][-1]["helper"], 2304)
        self.assertEqual(runs[0]["one"]["stages"][-1]["symbol"], 192)
