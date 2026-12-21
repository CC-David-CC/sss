import unittest

from tools.residual.grid_screen import SEEDS, matrix


class GridScreen(unittest.TestCase):
    def test_matched(self):
        rows = [
            {
                "mode": "q1-sum4",
                "peak_rate": 0.00055,
                "seed": s,
                "round": r,
                "fresh": r,
                "exact": r,
                "lost": 0,
                "fresh_loss": 1,
                "seconds": r * 2,
            }
            for s in SEEDS
            for r in range(1, 9)
        ]
        grid = list(matrix(rows))
        self.assertEqual(len(grid), 88)
        (cell,) = [v for v in grid if v["seeds"]]
        self.assertEqual((cell["fresh"], cell["seconds"]), (6.5, 16))
        (partial,) = [v for v in matrix(rows[:-8]) if v["seeds"]]
        self.assertIsNone(partial["fresh"])
        self.assertIsNone(partial["seconds"])
        self.assertIsNone(partial["fresh_4203"])
        for bad in [rows[:-1], rows + rows[:8]]:
            with self.assertRaises(ValueError):
                list(matrix(bad))
