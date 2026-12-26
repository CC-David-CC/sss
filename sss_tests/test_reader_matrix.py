import unittest

from tools.residual.reader_matrix import counts, interval, summary


class Retention(unittest.TestCase):
    def test_parts(self):
        for n in (192, 48):
            a = [0, 1, 1, 1]*(n//4)
            b = [0, 0, 1, 1]*(n//4)
            blocks = counts(a, b, n == 48)
            self.assertEqual(blocks, [8]*(n//16))
            with self.assertRaises(ValueError):
                counts(a[:-1], b, n == 48)

    def test_crossed(self):
        a, b = [[16]*12]*3, [[0]*12]*3
        self.assertEqual(interval(a, b), dict(total=576, delta=576, low=576, high=576))
        self.assertEqual(interval(b, a)["high"], -576)
        with self.assertRaises(ValueError):
            interval(a[:2], b)
        with self.assertRaises(ValueError):
            summary([])


class RecordedReaders(unittest.TestCase):
    def test_no_admission(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256

        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        curves = root/"curves.jsonl"
        self.assertEqual(file_sha256(curves), "69fc0c6a8dc70e6d0ee27a60db3c2290fc6a0187bfeae81ee8963d7dd0126aae")
        runs = list(map(json.loads, curves.read_bytes().splitlines()))
        report = summary(runs)
        self.assertEqual(report, json.loads((root/"summary.json").read_bytes()))
        for group in report.values():
            self.assertFalse(any(c["passed"] for c in group["cells"].values()))
        runs[2]["rows"][-1]["confirmation"]["pairs"]["transition"]["lost"] += 1
        with self.assertRaisesRegex(ValueError, "transitions"):
            summary(runs)
