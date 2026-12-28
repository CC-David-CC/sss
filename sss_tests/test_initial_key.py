"""Tests for the diagnostic of command changes following a change of key."""

import unittest

from tools.residual.learned.initial_key import by_key, correct

BA = ((0, 1, 0, 0), (0, 0, 1, 1))
BB = ((0, 1, 0, 0), (0, 1, 1, 1))


def rows(rule, tables=2):
    cases = []
    for t in range(tables):
        for k in range(12):
            yes, next_key = rule(t, k), rule(t, (k+1) % 12)
            cases.append((t, k, BA if yes else BB, BA if next_key else BB, yes, yes and next_key))
    return cases


class InitialKey(unittest.TestCase):
    def test_fields(self):
        self.assertTrue(correct(BA))
        for calls in (BB, BA[:1], (BA[0], (0, 0, 0, 1)), (BA[0], (0, 0, 1, 0))):
            self.assertFalse(correct(calls))

    def test_adjacent_keys(self):
        a, ids = by_key(rows(lambda t, k: k != 0), 2)
        self.assertEqual(ids, set(range(1, 12)))
        self.assertEqual((a["requested_BA"], a["strict"], a["lost_to_key"]), (22, 20, 2))
        self.assertEqual(a["invariant_keys"], 12)
        b, _ = by_key(rows(lambda t, k: k in (0, 11)), 2)
        self.assertEqual(b["strict"], 2)

    def test_identical_correct_totals_different_cause(self):
        a, u = by_key(rows(lambda t, k: k < 6), 2)
        b, v = by_key(rows(lambda t, k: t == 0), 2)
        self.assertEqual(a["requested_BA"], b["requested_BA"])
        self.assertEqual((a["invariant_keys"], b["invariant_keys"]), (12, 0))
        self.assertEqual((len(u), len(v)), (6, 0))
        self.assertEqual((a["correct_some_tables"], b["correct_some_tables"]), (0, 12))

    def test_other_errors(self):
        data = rows(lambda t, k: True)
        data[0] = (0, 0, BA, BA, False, False)
        a, _ = by_key(data, 2)
        self.assertEqual((a["lost_to_key"], a["further_losses"], a["strict"]), (0, 1, 23))

    def test_missing_duplicate_and_mixed(self):
        cases = rows(lambda t, k: True)
        for bad in (cases[1:], cases + cases[:1], [(0, 0, BA, BB, True, False)] + cases[1:],
                    [(0, 0, BA, BA, False, True)] + cases[1:]):
            with self.assertRaises(ValueError):
                by_key(bad, 2)
