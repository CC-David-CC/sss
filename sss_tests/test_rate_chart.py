import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from sss.records import file_sha256
from sss.suites.ascii_school.residual_report import read
from tools.residual.rate_chart import paired, render

ROOT = Path(__file__).resolve().parents[1] / "docs/residual"
SOURCE = ROOT / "fixture-v1/rate-jump-v1.json"


class RateChartTests(unittest.TestCase):
    def test_consistency(self):
        a = read(SOURCE)
        rows = paired(a, "jump")
        self.assertEqual(len(rows), 8)
        for total, group in zip(rows[-2:], (rows[:6:2], rows[1:6:2]), strict=True):
            for key in ["frozen258", "fresh258", "gained", "lost", "converted"]:
                self.assertEqual(total[key], sum(x[key] for x in group))
        self.assertEqual([r["fresh258"] for r in rows[-2:]], [49, 116])
        self.assertEqual([r["frozen258"] for r in rows[-2:]], [180, 486])

    def test_unpaired(self):
        for key, value in [
            ("rate", 1),
            ("policy", "mismatch"),
            ("sums", "Q8"),
            ("parent", "wrong"),
        ]:
            a = read(SOURCE)
            a["runs"][0]["config"][key] = value
            with self.assertRaises(ValueError):
                paired(a, "jump")
        with self.assertRaises(ValueError):
            paired(read(SOURCE), "stay")
        a = read(SOURCE)
        a["runs"].pop()
        with self.assertRaises(ValueError):
            paired(a, "jump")

    def test_reproduction(self):
        with TemporaryDirectory() as d:
            dst = Path(d) / "report"
            render(SOURCE, "jump", dst)
            for p in dst.iterdir():
                self.assertEqual(
                    file_sha256(p), file_sha256(ROOT / "rate-jump-258" / p.name)
                )
