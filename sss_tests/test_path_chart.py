import csv
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual.path_chart import matrix, render

ROOT = Path(__file__).resolve().parents[1] / "docs/residual"
SOURCE = ROOT / "fixture-v1/first-audit-v1.json"


class ChartTests(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "chart"
            render(SOURCE, dst)
            for path in dst.iterdir():
                self.assertEqual(
                    file_sha256(path), file_sha256(ROOT / "switch-258" / path.name)
                )
            ElementTree.parse(dst / "scores.svg")
            with (dst / "matrix.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 16)
            for i in range(0, 16, 4):
                total = rows[i + 3]
                for key in ("r257", "r258", "lost", "gained", "net", "fresh258"):
                    self.assertEqual(
                        int(total[key]), sum(int(r[key]) for r in rows[i : i + 3])
                    )
                self.assertAlmostEqual(
                    float(total["signed"]), 100 * int(total["net"]) / 2025
                )

    def test_bad_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "trial.json"
            for key, val in (
                ("seed", 4203),
                ("treatment", "ladder"),
                ("matching", "other"),
                ("replayed", 0),
            ):
                data = json.loads(SOURCE.read_bytes())
                data["runs"][0][key] = val
                p.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    matrix(p, False)
            data["runs"].pop()
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                matrix(p, False)

    def test_scale_study(self):
        src = ROOT / "fixture-v1/ternary-audit-v1.json"
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "chart"
            render(src, dst, True)
            for path in dst.iterdir():
                self.assertEqual(
                    file_sha256(path), file_sha256(ROOT / "ternary-258" / path.name)
                )
            r = matrix(src, True)
            self.assertEqual([x["fresh258"] for x in r[3::4]], [6, 248, 71, 71])
            for lo, hi, delta in (
                (0, 4, [88, 76, 78]),
                (8, 12, [5, 0, -5]),
                (0, 8, [16, 17, 32]),
                (4, 12, [-67, -59, -51]),
            ):
                self.assertEqual(
                    [r[hi + i]["fresh258"] - r[lo + i]["fresh258"] for i in range(3)],
                    delta,
                )
