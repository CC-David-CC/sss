import unittest
from pathlib import Path

from .schedule_sensitivity import sensitivity, summarize


class Sensitivity(unittest.TestCase):
    def test_pooled(self):
        results = {}
        for arm, dt in zip("PS", (1, 3)):
            results[1, arm, 0] = {"frozen": 10}
            results[1, arm, 48] = {"frozen": 12, "elapsed": dt, "lost": 1, "fresh": 9}
        self.assertEqual(summarize(results, [1]), (4, 4, 1, 2, 18))

    def test_seed_removal(self):
        root = Path(__file__).resolve().parents[2] / "docs/residual/equal-pairs"
        rows = list(sensitivity(root))
        self.assertEqual([r["runs"] for r in rows], [6, 4, 4, 4])
        self.assertEqual(
            [r["blocked_net"] - r["mixed_net"] for r in rows], [16, 10, 21, 1]
        )
        self.assertEqual(rows[-1]["fresh_difference"], 1)
