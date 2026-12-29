"""Checks for SUSTAIN control reductions on fictional readers."""

from itertools import product
import unittest

from sss_tests.test_reader_sustain_verify import example
from tools.residual.reader_sustain_controls import (
    ARMS, N, OFFSETS, PROGRAMS, SEEDS, SHORTCUTS, SPLITS, comparison, edit_counts, response, tables,
)


def fixed():
    return dict(solver=N, **dict.fromkeys(SHORTCUTS, 2))


class Controls(unittest.TestCase):
    def test_strict_margin(self):
        controls = dict(fixed(), reversed=6)
        r = comparison(controls, 6, 5)
        self.assertEqual((r["native_margin"], r["path_margin"]), (0, -1))
        self.assertEqual(comparison(controls, 7, 9)["path_margin"], 3)
        with self.assertRaises(ValueError):
            comparison(dict(controls, solver=N-1), 6, 6)
        del controls["identity"]
        with self.assertRaises(ValueError):
            comparison(controls, 7, 9)

    def test_location_cannot_establish_use(self):
        r = dict(symbol=60, stop=30, exact=10, joint=80, first_row=93, second_row=81,
                 trace_first=96, trace_second=96)
        x = response(r)
        self.assertEqual((x["symbol_only"], x["stop_only"], x["neither"]), (50, 20, 16))
        self.assertEqual((x["rows_right_answer_wrong_min"], x["rows_right_answer_wrong_max"]), (70, 80))
        with self.assertRaises(ValueError):
            response(dict(r, exact=31))
        with self.assertRaises(ValueError):
            response(dict(r, joint=75))

    def test_correct_edits(self):
        for name in ("order", "alternative", "key", "first", "second"):
            flips = 10 if name in ("order", "alternative") else 86
            r = edit_counts(name, dict(flips=flips, both=72))
            self.assertEqual((r["native_behavior_only"], r["native_opposite"]), (14, 10))
            with self.assertRaises(ValueError):
                edit_counts(name, dict(flips=flips, both=87))

    def test_all_cells(self):
        report = example()[0]
        controls = {p: {k: dict(strict=fixed()) for k in PROGRAMS} for p in SPLITS}
        reports = {s: dict(report, seed=s, controls=controls) for s in SEEDS}
        scores, edits = tables(reports).values()
        for rows, n in ((scores, 1152), (edits, 5760)):
            self.assertEqual(len(rows), n)
            self.assertEqual({(r["seed"], r["arm"], r["offset"], r["panel"], r["program"]) for r in rows},
                             set(product(SEEDS, ARMS, OFFSETS, SPLITS, PROGRAMS)))
        self.assertEqual({r["practice"] for r in scores if r["program"] == "BA"}, {None})
        self.assertTrue(all(r["control_native_margin"] == N-2 for r in scores))
        report["arms"]["target"]["rows"][0]["fit"]["BA"] = 0
        with self.assertRaises(ValueError):
            tables(reports)
