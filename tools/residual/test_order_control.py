import unittest
from itertools import combinations

from .order_control import contrast, expected


class TimeOrder(unittest.TestCase):
    def test_exhaustive(self):
        for k in range(8):
            states = list(map(set, combinations(range(7), k)))
            for lag in range(4):
                observed = sum(
                    i - 1 not in h and set(range(i, i + lag + 1)) <= h
                    for h in states
                    for i in range(1, 4)
                )
                self.assertAlmostEqual(expected(7, k, 3, lag), observed / len(states))

    def test_streak(self):
        result = contrast({0}, [set()] * 32 + [{0}] * 33)
        self.assertEqual(result["actual_32"], 1)
        self.assertLess(result["expected_32"], 1e-12)
        with self.assertRaises(ValueError):
            expected(65, 33, 33, 32)
