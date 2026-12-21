import math
import unittest
from sss.signed import (
    performance,
    transition,
    changes,
    adjusted,
    confidence,
    utility,
    clustered,
)


class Signed(unittest.TestCase):
    def test_counts(self):
        for right, net in [(0, -216), (106, -4), (108, 0), (138, 60), (216, 216)]:
            r = performance(right, 216 - right, baselines={"terminal": 0.5})
            self.assertEqual(r["net"], net)
            self.assertAlmostEqual(r["normalized"], 200 * r["accuracy"] - 100)
            self.assertAlmostEqual(r["normalized"], r["baselines"]["terminal"]["score"])
        z = performance(1, 0, 1, 3, baselines={"perfect": 1})
        self.assertEqual((z["n"], z["normalized"], z["failure"]), (2, 50, 3))
        self.assertIsNone(z["baselines"]["perfect"]["score"])
        self.assertIsNone(performance(0, 0, failure=2)["net"])
        self.assertEqual(adjusted(0.1, 0.1), 0)
        self.assertAlmostEqual(adjusted(0, 0.1), -100 / 9)
        for v in [True, 1.5, -2]:
            with self.assertRaises(ValueError):
                performance(v, 3)

    def test_transitions(self):
        d = transition(
            dict(a=True, b=False, c=True, d=False),
            dict(c=False, b=True, a=True, d=False),
        )
        self.assertEqual(d, changes(4, 1, 1, 1, 1))
        self.assertIsNone(changes(1, 0, 0, 0, 1)["retention"])
        for q in [dict(x=True), dict(a=1)]:
            with self.assertRaises(ValueError):
                transition(dict(a=False), q)
        with self.assertRaises(ValueError):
            changes(4, 2, 2, 1, 0)

    def test_preferences_and_information(self):
        cases = [(1, "wrong"), (3, "correct"), (1, "failure")]
        self.assertEqual(utility(cases, {1: (3, 3), 3: (1, 1)})["normalized"], -50)
        self.assertEqual(utility(cases, {1: (1, 3), 3: (1, 1)})["per_case"], -1)
        self.assertIsNone(utility(cases, {1: (1, 3), 3: (1, 1)})["normalized"])
        for p in (0.25, 0.5, 0.75, 1):
            c = confidence([(math.log(p), 1.0, True)], 0.5)
            self.assertAlmostEqual(c["bits"], math.log2(2 * p))
            self.assertEqual(c["ece"], 0)
        with self.assertRaises(ValueError):
            confidence([(math.nan, 1, True)], 0.5)
        x = clustered([-1, 1] * 18)
        self.assertEqual(x, clustered([-1, 1] * 18))
        self.assertLess(x["low"], 0)
        self.assertGreater(x["high"], 0)
