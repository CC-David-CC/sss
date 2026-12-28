"""Check bounds against all individual pass histories on small fixed populations."""

from collections import defaultdict
from itertools import product
import unittest

from tools.residual.reader_retained_gains import ARMS, ORDERS, SEEDS, SIZES, STEPS, bounds, summarize


def records(steps=STEPS):
    for seed, panel, orders, arm, t in product(SEEDS, SIZES, ORDERS, ARMS, steps):
        n = SIZES[panel] * (3 if orders == "familiar" else 1)
        yield dict(seed=str(seed), panel=panel, orders=orders, arm=arm, step=str(t),
                   total=str(n), strict="3", retained="2", lost="1", gained="1")


class Gains(unittest.TestCase):
    def test_exhaustive_membership(self):
        for n, blocks in ((1, 2), (2, 3), (3, 4), (4, 3), (2, 6)):
            observed = defaultdict(set)
            for masks in product(range(1 << n), repeat=blocks + 1):
                profile = tuple((b.bit_count(), (a & b).bit_count()) for a, b in zip(masks, masks[1:]))
                wins = (~masks[0] & masks[-2] & masks[-1]).bit_count()
                observed[masks[0].bit_count(), profile].add(wins)
            for (base, history), values in observed.items():
                low, high = bounds(n, base, history)
                self.assertEqual(values, set(range(low, high + 1)))

    def test_identical_totals_different_churn(self):
        self.assertEqual(bounds(10, 5, [(5, 5), (5, 5)]), (0, 0))
        self.assertEqual(bounds(10, 5, [(5, 0), (5, 5)]), (5, 5))
        self.assertEqual(bounds(10, 5, [(5, 3), (4, 3)]), (0, 2))

    def test_fork_and_retained_are_not_enough(self):
        self.assertEqual(bounds(1728, 498, [(590, 445), (571, 542)]), (97, 145))
        self.assertEqual(bounds(1728, 0, [(590, 0), (571, 542)]), (542, 542))

    def test_invalid(self):
        for args in ((0, 0, []), (8, 9, [(4, 2), (4, 4)]), (10, 5, [(3, 2)]),
                     (8, 4, [(6, 1), (6, 4)]), (8, 0, [(0, 0), (8, 1)]),
                     (8, True, [(1, 1), (1, 1)]), (8, 2, [(2, 2), (2., 2)])):
            with self.assertRaises(ValueError):
                bounds(*args)

    def test_matched_histories(self):
        for steps in (STEPS[:2], STEPS):
            rows = list(records(steps))
            got = summarize(rows)
            self.assertEqual(got, summarize(reversed(rows)))
            self.assertEqual(len(got), 54)
            self.assertTrue(all(row[4] == steps[-1] and row[6:8] == (3, 2) for row in got))

    def test_mixed_or_duplicate(self):
        rows = list(records())
        for broken in (rows[1:], rows + rows[:1], rows[:108]):
            with self.assertRaises(ValueError):
                summarize(broken)
        for name in ("retained", "strict", "lost", "gained", "seed", "total", "step"):
            other = [{**rows[0], name: "7"}, *rows[1:]]
            with self.assertRaises(ValueError):
                summarize(other)
