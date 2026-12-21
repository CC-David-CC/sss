import csv
import unittest
from pathlib import Path

from .skill_attribution import explain, read


class Attribution(unittest.TestCase):
    def test_prior_decision(self):
        root = Path(__file__).resolve().parents[2] / "docs/residual/dense1024"
        with (root / "skills.csv").open() as f:
            rows = list(csv.DictReader(f))
        decision = read(root / "decisions.json")[-1]
        cells = explain(rows, decision)
        self.assertEqual(len(cells), 63)
        self.assertAlmostEqual(
            sum(r["fresh_contribution_pp"] for r in cells) / 3, 2.546812996031742
        )
        with self.assertRaises(ValueError):
            explain(rows[:-1], decision)
        decision["fresh"]["by_seed"].reverse()
        with self.assertRaises(ValueError):
            explain(rows, decision)
