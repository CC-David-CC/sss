"""Decision tests for later learning, loss of fit and shared successes."""

from itertools import product
from random import Random
import unittest

from tools.residual.reader_rehearse_fit import (
    FIT, GRID, HIGH, LOW, MILESTONES, STRICT, category, diagnose, familiar, shared,
)


def grid(value, shifts=()):
    return dict.fromkeys(GRID, value) | {GRID[j]: n for j, n in shifts}


class Acquisition(unittest.TestCase):
    def test_integer_boundaries_and_omitted_program(self):
        self.assertEqual((FIT, HIGH, LOW, STRICT), (274, 260, 72, 87))
        self.assertEqual([category(n) for n in (71, 72, 259, 260)], ["low", "intermediate", "intermediate", "high"])
        self.assertEqual(familiar(dict(AA=95, AB=96, BB=69, BA=96)), 260)
        with self.assertRaises(ValueError):
            familiar(dict(AA=97, AB=96, BB=69))
        for value in (-1, 289, 1.0, True):
            with self.assertRaises(ValueError):
                category(value)

    def test_first_fit_never_moves(self):
        a = grid(275, [(0, 0), (1, 273), (2, 274), (3, 273)])
        r = diagnose(a, grid(0, [(-2, 260), (-1, 260)]))
        self.assertEqual((r["first_fit"], r["fit_lost"], r["fit_back"]), (6144, 9216, 12288))
        self.assertEqual((r["trajectory"], r["sustained"], r["last_pair"]), ("practice_interrupted", 0, 1))

    def test_low_anchor_followed_by_confirmation(self):
        a = grid(274, [(0, 273)])
        r = diagnose(a, grid(71, [(-2, 260), (-1, 260)]))
        self.assertEqual((r["sustained"], r["trajectory"], r["first_fit"]), (1, "sustained_late", 3072))
        self.assertEqual((r["lag_to_first"], r["lag_to_pair"]), (21504, 24576))
        self.assertEqual((r["pair_start"], r["pair_end"]), (24576, 27648))
        self.assertIsNone(r["later_joint_drop"])

    def test_zero_is_not_missing_and_prior_high_is_not_delayed(self):
        a = grid(288)
        x = diagnose(a, grid(288))
        self.assertEqual((x["first_fit"], x["first_high"], x["trajectory"]), (0, 0, "high_at_fit"))
        a[0] = 0
        x = diagnose(a, grid(288, [(1, 0)]))
        self.assertEqual((x["earlier_high"], x["trajectory"], x["sustained"]), (1, "previously_high", 0))

    def test_censoring_and_intermediate_start(self):
        for a, b, label in (
            (grid(273), grid(288), "no_fit"),
            (grid(274), grid(72), "intermediate_at_fit"),
            (grid(274), grid(71), "no_late_pair"),
            (grid(273, [(-2, 274), (-1, 274)]), grid(0), "short_followup"),
            (grid(274), grid(0, [(-1, 288)]), "unconfirmed_final"),
        ):
            with self.subTest(label=label):
                r = diagnose(a, b)
                self.assertEqual((r["trajectory"], r["sustained"]), (label, 0))
                self.assertIsNone(r["lag_to_pair"])

    def test_first_pair_loss_and_recovery(self):
        b = grid(60, [(2, 260), (3, 271)])
        r = diagnose(grid(274), b)
        self.assertEqual((r["trajectory"], r["pair_end"], r["later_joint_drop"]), ("later_drop", 9216, 12288))
        b[24576] = b[27648] = 260
        r = diagnose(grid(274), b)
        self.assertEqual((r["sustained"], r["pair_end"], r["later_joint_drop"]), (1, 9216, 12288))

    def test_both_milestones_count(self):
        self.assertEqual(MILESTONES, (12288, 24576))
        for x, y, triage in ((143, 71, "stall"), (144, 71, "unresolved"), (143, 72, "unresolved"),
                             (274, 260, "acquired"), (273, 260, "unresolved"), (274, 259, "unresolved")):
            self.assertEqual(diagnose(grid(x), grid(y))["triage"], triage)
        for i in MILESTONES:
            a = grid(274)
            a[i] = 273
            self.assertEqual(diagnose(a, grid(260))["triage"], "unresolved")

    def test_missing_or_stray_measurement(self):
        for t in (24576, 24577):
            a = grid(288)
            if t in a:
                del a[t]
            else:
                a[t] = 288
            with self.assertRaises(ValueError):
                diagnose(a, grid(260))

    def test_exhaustive_post_fit_paths(self):
        for first in range(len(GRID)):
            a = grid(274, ((t, 0) for t in range(first)))
            for pattern in product((False, True), repeat=len(GRID)-first-1):
                b = grid(71, ((first+1+j, 260) for j, hit in enumerate(pattern) if hit))
                result = diagnose(a, b)
                pairs = [j for j in range(1, len(pattern)) if pattern[j-1] and pattern[j]]
                expected = GRID[first+1+pairs[0]] if pairs else None
                self.assertEqual(result["pair_end"], expected)
                self.assertEqual(result["sustained"], pattern[-2:] == (True, True))


class Retention(unittest.TestCase):
    def test_right_margins_can_hide_swaps(self):
        self.assertEqual(shared([[0, 9], [3, 87]], MILESTONES, MILESTONES), 87)
        self.assertEqual(shared([[1, 9], [2, 9], [3, 78]], MILESTONES, MILESTONES), 78)
        self.assertEqual(shared([[5, 96]], (12288, 15360, 24576), MILESTONES), 96)

    def test_whole_window_against_starts(self):
        from collections import Counter
        rng = Random(7)
        stamps = tuple(range(24))
        masks = [rng.getrandbits(24) for _ in range(96)]
        counts = sorted(Counter(masks).items())
        for i, j in product(stamps, repeat=2):
            if i > j:
                continue
            window = stamps[i:j+1]
            baseline = sum(all(mask >> b & 1 for b in window) for mask in masks)
            self.assertEqual(shared(counts, stamps, window), baseline)

    def test_reject_bad_rows_and_times(self):
        for counts in ([[1, 97]], [[2, 95], [1, 1]], [[4, 96]], [[True, 96]], [[1, 95]]):
            with self.assertRaises(ValueError):
                shared(counts, MILESTONES, MILESTONES)
        for times in ([], [12288.], [12288, 12288], [0]):
            with self.assertRaises(ValueError):
                shared([[3, 96]], MILESTONES, times)
