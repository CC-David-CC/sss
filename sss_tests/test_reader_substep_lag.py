"""Synthetic threshold checks only. The final cohort is still required."""

import unittest

from tools.residual.reader_substeps_lag import FIRST, MILESTONES, STEP, classify


class Lag(unittest.TestCase):
    def setUp(self):
        self.end = MILESTONES[-1]
        self.trace = {s: (2189, 1556) for s in range(FIRST, self.end + 1, STEP)}
        self.trace[FIRST] = (2188, 150)
        self.trace[FIRST + STEP] = (2189, 431)

    def test_first_fit_and_two_subsequent_readings(self):
        for end in MILESTONES:
            out = classify({s: v for s, v in self.trace.items() if s <= end}, end)
            self.assertEqual(out["first_fit"], 49152)
            self.assertEqual(out["first_pair"], 73728)
            self.assertEqual(out["lag"], 24576)
            self.assertTrue(out["qualified"])

    def test_never_reanchor(self):
        for n, level in ((432, "intermediate"), (1555, "intermediate"), (1556, "high")):
            self.trace[49152] = (2189, n)
            result = classify(self.trace, self.end)
            self.assertEqual(result["at_fit"], level)
            self.assertFalse(result["qualified"])
        self.trace[49152] = (2189, 431)
        self.trace[FIRST] = (2188, 1556)
        self.assertFalse(classify(self.trace, self.end)["qualified"])

    def test_loss_and_return(self):
        self.trace[98304] = (2189, 1555)
        outcome = classify(self.trace, self.end)
        self.assertEqual(outcome["later_drops"], [98304])
        self.assertTrue(outcome["qualified"])
        self.trace[98304] = (2188, 1556)
        outcome = classify(self.trace, self.end)
        self.assertEqual(outcome["breaks"], [98304])
        self.assertTrue(outcome["last_pair"])
        self.assertFalse(outcome["qualified"])

    def test_short_followup(self):
        self.trace = dict.fromkeys(self.trace, (0, 0))
        self.assertIsNone(classify(self.trace, self.end)["first_fit"])
        self.trace[135168] = (2304, 0)
        self.trace[147456] = (2304, 1728)
        out = classify(self.trace, self.end)
        self.assertFalse(out["qualified"])
        self.assertIsNone(out["lag"])

    def test_incomplete_or_bad_counts(self):
        for bad in ((2305, 1728), (0, 1729), (-1, 0), (True, 0)):
            with self.assertRaises(ValueError):
                classify({**self.trace, FIRST: bad}, self.end)
        del self.trace[86016]
        with self.assertRaises(ValueError):
            classify(self.trace, self.end)
