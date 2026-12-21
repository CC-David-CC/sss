import csv
import unittest
from pathlib import Path

from .dense_windows import summary


class Windows(unittest.TestCase):
    def test_reconcile(self):
        root = Path(__file__).resolve().parents[2] / "docs/residual/dense512"
        with (root / "skills.csv").open() as f:
            rows = list(csv.DictReader(f))
        out = list(summary(rows, 512))
        self.assertEqual(len(out), 63)
        with (root / "rounds.csv").open() as f:
            expected = sum(
                int(r["fresh"]) for r in csv.DictReader(f) if int(r["round"]) > 448
            )
        self.assertEqual(sum(r["fresh_current"] for r in out), expected)
        for bad in (
            rows[:-1],
            rows + [rows[-1]],
            [*rows[:-1], dict(rows[-1], fresh_correct="9")],
        ):
            with self.assertRaises(ValueError):
                list(summary(bad, 512))
