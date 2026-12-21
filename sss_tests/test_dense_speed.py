import unittest

from tools.residual.dense_speed import slopes


class Speed(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {
                "seed": 1,
                "round": i,
                "seconds": i * 2,
                "exact": 1,
                "fresh": 5 - i,
                "retained": 0,
                "gained": 1,
                "lost": int(i > 1),
            }
            for i in range(1, 5)
        ]

    def test_turnover(self):
        (row,) = slopes(self.rows, 2)
        self.assertEqual(
            (row["fresh_gain_per_second"], row["frozen_net"], row["lost"]), (-0.5, 0, 2)
        )

    def test_bad(self):
        for update in (
            {"seconds": 6},
            {"seconds": "nan"},
            {"round": 5},
            {"lost": 0},
            {"fresh": 169},
            {"seed": 2},
        ):
            with self.assertRaises(ValueError):
                list(slopes([*self.rows[:-1], self.rows[-1] | update], 2))
        with self.assertRaises(ValueError):
            list(slopes(self.rows[:-1], 2))
