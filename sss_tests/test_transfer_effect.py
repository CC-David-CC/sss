import unittest

from tools.residual.transfer_effect import effects


class EffectsTest(unittest.TestCase):
    def test_block(self):
        rows = [
            {
                "seed": seed,
                "treatment": f"{a}-{r}-q4",
                "rate": 0.00055 / d,
                "parent": str(seed),
                "implementation": "same",
                "matching": "same",
                "parent_fresh": "80",
                "first": 1,
                "fresh": int(a == "jump" and d == 16),
                "frozen": 2,
                "lost": 1,
                "gain_per_second": 0,
            }
            for seed in (4201, 4202, 4203)
            for a in ("stay", "jump")
            for r, d in (("quarter", 4), ("sixteenth", 16))
        ]
        self.assertEqual(effects(rows)[0], (4201, "fresh", 0, 1, 1))
        for bad in (
            rows[1:],
            rows + rows[:1],
            [dict(rows[0], matching="other")] + rows[1:],
        ):
            with self.assertRaises(ValueError):
                effects(bad)
