"""Synthetic counts only. No scored branches are required."""

from itertools import product
import unittest

from sss_tests.test_reader_signal_verify import example
from tools.residual.reader_signal_contrasts import (
    COMPARISONS, EXPECTED, N, SEEDS, SIGNALS, components, delta, direction, match, tables,
)


def fixtures():
    return {s: dict(example()[0], seed=s) for s in SEEDS}


class SignalContrasts(unittest.TestCase):
    def test_all_binary_corners(self):
        for a, t, r, b, s in product((0, N), repeat=5):
            arms = dict(answer=a, trace=t, native=r, both=b, shift=s)
            out = delta(arms, N)
            self.assertEqual(tuple(out), COMPARISONS)
            self.assertEqual(out["both_minus_native"], b-r)
            self.assertEqual(out["both_minus_shift"], b-s)
            self.assertEqual(out["interaction"], out["both_minus_trace"]-out["native_minus_answer"])
            self.assertEqual(out["trace_minus_answer"]+out["both_minus_trace"], b-a)
            self.assertEqual(out["answer_minus_initial"], a-N)
            self.assertEqual(out["interaction"], delta(dict(arms, shift=N-s), 0)["interaction"])

    def test_bad_counts(self):
        for value in (True, -1, N+1, 1.5):
            with self.assertRaises(ValueError):
                delta(dict.fromkeys(SIGNALS, value), N)
        with self.assertRaises(ValueError):
            delta(dict(answer=N), N)

    def test_ties_and_reversals(self):
        for positive, expected in (([1]*6, 1), ([1]*5+[0], 0), ([1]*5+[-1], 0), ([0]*6, 0)):
            self.assertEqual(direction(positive)["common"], expected)
            self.assertEqual(direction([-v for v in positive])["common"], -expected)
        with self.assertRaises(ValueError):
            direction([1]*5)

    def test_same_totals_can_hide_complete_turnover(self):
        row = dict(kept=0, gained=N//2, lost=N//2)
        result = match(row, N//2, N//2)
        self.assertEqual((result["net"], result["changed"], result["neither"]), (0, N, 0))
        with self.assertRaises(ValueError):
            match(dict(row, kept=1), N//2+1, N//2+1)
        with self.assertRaises(ValueError):
            match(row, N//2, N//2-1)

    def test_no_effect_and_corruption(self):
        data = fixtures()
        out = tables(data)
        self.assertEqual({k: len(v) for k, v in out.items()}, EXPECTED)
        self.assertTrue(all(r["ties"] == 6 for r in out["signs"]))
        self.assertTrue(all(not r["changed"] for r in out["pairs"]))
        self.assertTrue(all(r["clipped"] == r["offset"] for r in out["batches"]))
        pair = data[7612]["pairs"][0]
        pair.update(kept=N-1, lost=1, gained=1)
        with self.assertRaises(ValueError):
            tables(data)
        data[7612]["pairs"].pop()
        with self.assertRaises(ValueError):
            tables(data)
        del data[7612]
        with self.assertRaises(ValueError):
            tables(data)

    def test_stop_cannot_exceed_admissions(self):
        row = example()[0]["arms"]["trace"]["rows"][1]
        scores = row["scores"]["fresh"]
        scores["programs"]["BA"]["arms"]["self_full"]["valid"] = N-1
        with self.assertRaises(ValueError):
            components(scores, row["native"]["fresh"])

    def test_direction_and_clock_of_a_matched_loss(self):
        data = fixtures()
        # Change exactly one native count and the four corresponding intersections.
        fork = data[7614]
        fork["arms"]["both"]["rows"][2]["native"]["fresh"]["AA"].update(
            symbol=N-2, exact=N-2, key_both=N-4, order_both=N-2, three=N-4)
        for r in fork["pairs"]:
            if (r["offset"], r["panel"], r["metric"]) == (8, "fresh", "AA"):
                if r["before"] == "both":
                    r.update(kept=N-2, gained=2)
                if r["after"] == "both":
                    r.update(kept=N-2, lost=2)
        out = tables(data)
        changes = [r for r in out["effects"] if r["both_minus_native"]]
        self.assertEqual(len(changes), 1)
        r, = changes
        self.assertEqual((r["seed"], r["offset"], r["panel"], r["metric"]), (7614, 8, "fresh", "AA"))
        self.assertEqual((r["both_minus_native"], r["both_minus_shift"], r["interaction"]), (-2, -2, -2))
        rows = [r for r in out["pairs"] if r["changed"]]
        self.assertEqual([r["net"] for r in rows], [-2, -2, -2, 2])
