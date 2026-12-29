"""Paired controls with known individual histories, no trained model required."""

from copy import deepcopy
from itertools import product
from random import Random
import unittest

from sss_tests.test_reader_sustain_timeline import histogram, pick
from tools.residual.reader_keep_effects import (
    ACTIVE, AFTER, CHECKS, FORK, INTERFACES, LENGTH, MASK, N, SEEDS, SPLITS,
    checked, decisions, paired, sparse,
)


UNIVERSE = set(range(N))


def expected(cases, left, right):
    left, right = left & cases, right & cases
    return dict(n=len(cases), discard=len(left), keep=len(right), both=len(left & right),
                keep_only=len(right-left), discard_only=len(left-right),
                neither=len(cases-left-right), net=len(right)-len(left))


def effects(off, on, sham=False):
    # Extra historical bits should be checked but excluded from the withdrawal interval.
    history = [{i} for i in range(FORK)] + off
    return dict(paired(histogram(off+on), histogram(history), sham))


class Paired(unittest.TestCase):
    def test_every_cell_against_raw_sets(self):
        rng = Random(71)
        for _ in range(16):
            def draws():
                return [set(rng.sample(range(N), rng.randint(0, N))) for _ in AFTER]
            x, y = draws(), draws()
            y[0] = x[0]
            actual = effects(x, y)
            self.assertEqual(tuple(actual), AFTER)
            for i, t in enumerate(AFTER):
                self.assertEqual(actual[t], dict(
                    current=expected(UNIVERSE, x[i], y[i]),
                    passed=expected(x[0], x[i], y[i]),
                    missed=expected(UNIVERSE-x[0], x[i], y[i]),
                    continuous=expected(x[0], set.intersection(*x[:i+1]), set.intersection(*y[:i+1])),
                ))

    def test_identical_totals_hide_an_exchange(self):
        left = [set(range(48))]*LENGTH
        right = [left[0]]+[UNIVERSE-left[0]]*(LENGTH-1)
        last = effects(left, right)[AFTER[-1]]
        self.assertEqual(last["current"]["net"], 0)
        self.assertEqual(last["current"]["both"], 0)
        self.assertEqual(last["current"]["keep_only"], 48)
        self.assertEqual(last["missed"]["net"], 48)
        self.assertEqual(last["continuous"]["net"], -48)

    def test_return_is_not_continuous(self):
        on = [UNIVERSE]*LENGTH
        off = on.copy()
        off[1] = set()
        end = effects(off, on)[3072]
        self.assertEqual(end["continuous"]["keep_only"], N)
        self.assertEqual(end["passed"]["both"], N)
        self.assertEqual(end["current"]["net"], 0)

    def test_no_boundary_success(self):
        off = [set()]*LENGTH
        end = effects(off, [set()]+[UNIVERSE]*(LENGTH-1))[3072]
        self.assertEqual(end["continuous"]["n"], 0)
        self.assertEqual(end["missed"]["keep_only"], N)

    def test_single_missing_initial_start_rejected(self):
        off = [UNIVERSE]*LENGTH
        with self.assertRaisesRegex(ValueError, "initial"):
            effects(off, [UNIVERSE-{0}]+off[1:])

    def test_sham_must_reproduce_individuals(self):
        off = [{0}]*LENGTH
        self.assertEqual(effects(off, off, True)[8]["continuous"]["both"], 1)
        with self.assertRaisesRegex(ValueError, "Sham"):
            effects(off, [{0}]+[{1}]*(LENGTH-1), True)

    def test_discard_must_replay_every_reading_jointly(self):
        # All totals are equal. Off changes after the first reading in the second case.
        prior = [[0, 95], [MASK << FORK, 1]]
        steady = histogram([{0}]*LENGTH+[{0}]*LENGTH)
        broken = histogram([{0}]+[{1}]*(LENGTH-1)+[{0}]*LENGTH)
        self.assertTrue(checked(steady, prior, False))
        with self.assertRaisesRegex(ValueError, "histories"):
            checked(broken, prior, False)

    def test_invalid_sparse_records(self):
        for bad in ([], [[0, 95]], [[0, 1], [0, 95]], [[1, 1], [0, 95]], [[1, True], [3, 95]],
                    [[-1, 96]], [[False, 96]], [[0, 96.0]], [[1, 0], [2, 96]], [[1 << 18, 96]],
                    [[0, 1, 95]], [[0, 97]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                sparse(bad, 18)


def consistent():
    result = {}
    for seed, a, panel, metrics, t in product(SEEDS, ACTIVE, SPLITS, INTERFACES.values(), CHECKS):
        for metric in metrics:
            for group in ("current", "continuous"):
                result[seed, a, panel, metric, t, group] = dict(n=96, net=2 if a == "target" else -2)
    return result


class Decisions(unittest.TestCase):
    def test_both_directions(self):
        rows = decisions(consistent())
        self.assertEqual(len(rows), 8)
        for row in rows:
            self.assertEqual(row["pairs"], 6)
            self.assertEqual(row["result"], "benefit" if row["arm"] == "target" else "cost")
            self.assertEqual(row["checks_per_pair"], 2 if row["decision"] == "continuous" else 6)

    def test_one_tie_blocks_only_the_relevant_gate(self):
        grid = consistent()
        for time, metric, panel in product(CHECKS, ("BA", "BA_strict"), SPLITS):
            mixed = deepcopy(grid)
            mixed[7614, "target", panel, metric, time, "current"]["net"] = 0
            rows = decisions(mixed)
            failed, = [row for row in rows if row["result"] == "no_common_sign"]
            self.assertEqual((failed["arm"], failed["interface"], failed["decision"], failed["all_positive"]),
                             ("target", "native", "current", 5))

    def test_empty_anchor_blocks_retention(self):
        grid = consistent()
        grid[7613, "swap", SPLITS[0], "strict", 3072, "continuous"] = dict(n=0, net=0)
        row = pick(decisions(grid), arm="swap", decision="continuous", interface="external")
        self.assertEqual(row["result"], "empty_baseline")
        self.assertEqual(row["no_opportunity"], 1)
        self.assertEqual(row["all_negative"], 5)

    def test_missing_comparison_rejected(self):
        grid = consistent()
        del grid[7613, "swap", SPLITS[0], "path", 3072, "continuous"]
        with self.assertRaises((ValueError, KeyError)):
            decisions(grid)
