"""Verify the time ordering, matched panels and signs of the rotation analysis."""

from copy import deepcopy
import csv
import unittest

from tools.residual.reader_substeps_order_grid import cohort, grid, join
from tools.residual.reader_substeps_order_windows import (
    build, check_transition, encode, pairs, readings, relation, score, summary, window_rows,
)
from .test_reader_substep_order_grid import fixture


class RankIntervals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        originals = cohort("packet", "staged", 49152)
        cls.runs = join(originals, fixture(originals, 49152), 49152)

    def test_all_identical_within_parent(self):
        data = build(self.runs)
        self.assertEqual({k: len(v) for k, v in data.items()},
                         dict(windows=120, outcomes=60, directions=600, summary=80))
        for row in data["summary"]:
            self.assertEqual(row["both_tie"], 10 if row["set"] == "primary" else 5)
        for k, rows in data.items():
            text = encode(rows)
            self.assertEqual(len(list(csv.DictReader(text.splitlines()))), len(rows), k)
            self.assertNotIn("\r", text)
            self.assertTrue(text.endswith("\n"))

    def test_frozen_fourth_window_and_orientation(self):
        windows = window_rows(self.runs)
        scores = readings(self.runs)
        for r in windows:
            late = r["end"] > 36864
            p = r["phase"]
            r.update(answer=p if late else 2-p, helper=0, first=p, second=2-p)
        for r in scores.values():
            p = r["phase"]
            r.update(original_1=11-p, original_2=31+p, original_change=20+2*p)
        votes = pairs(scores, windows)
        for r in votes:
            if r["measure"] == "original":
                self.assertEqual(r["earlier_gap"], r["a"]-r["b"])
                self.assertEqual(r["final_gap"], r["b"]-r["a"])
                self.assertEqual(r["change_a"], 20+2*r["a"])
                self.assertEqual(r["change_b"], 20+2*r["b"])
                verdict = dict(answer="agrees", helper="predictor_tie", first="disagrees",
                               second="agrees", earlier="disagrees")
                self.assertEqual(r["verdict"], verdict[r["predictor"]])
        for r in windows:
            if r["end"] != 36864:
                r.update(answer=0, helper=0, first=0, second=0)
        self.assertEqual(pairs(scores, windows), votes)

    def test_weighted_intervals(self):
        runs = dict(self.runs)
        k = grid()[0]
        a, b = runs[k]
        rows = []
        start = a["design"]["start"]
        for j, n in enumerate((1024, 2048, 3072, 3072, 3072)):
            step = start+n
            rows.append(dict(step=step, interval={"C": dict(count=n, mean=[j*3+c for c in range(14)])}))
            start = step
        runs[k] = [dict(a, rows=rows), b]
        first = window_rows(runs)[0]
        self.assertEqual((first["answer"], first["helper"], first["first"], first["second"]), (2, 3, 10, 11))
        rows[0]["interval"]["C"]["mean"][9] = float("nan")
        with self.assertRaises(ValueError):
            window_rows(runs)

    def test_tie_accounting(self):
        for x, y, v in [(1, 0, "outcome_tie"), (0, 1, "predictor_tie"), (0, 0, "both_tie"),
                        (-1, -1, "agrees"), (1, -1, "disagrees")]:
            self.assertEqual(relation(x, y), v)
        with self.assertRaises(ValueError):
            relation(2, 1)
        with self.assertRaises(ValueError):
            summary(build(self.runs)["directions"][:-1])

    def test_six_views_and_oracle(self):
        item = self.runs[grid()[0]][0]["rows"][-1]["scores"]["fresh"]["native"]["cells"]["omitted"]
        with self.assertRaises(ValueError):
            score(item, 1728)
        for k in ("solver", "family"):
            edited = deepcopy(item)
            if k == "solver":
                edited["controls"]["solver"]["strict"] -= 1
            else:
                edited["stages"][-1]["common"]["total"] -= 1
            with self.assertRaises(ValueError):
                score(edited, 576)

    def test_matching_is_required(self):
        counts = dict(retained=0, gained=3, lost=3)
        self.assertEqual(check_transition(3, 3, counts, 7)["neither"], 1)
        for n, t in [(5, counts), (6, dict(counts, lost=2)), (9, dict(counts, gained=-1))]:
            with self.assertRaises(ValueError):
                check_transition(3, 3, t, n)
        cell = next(k for k in grid() if k[-1])
        a, b = self.runs[cell]
        for key in ("panels", "practice", "initial", "composition", "boundary", "parent"):
            runs = dict(self.runs)
            runs[cell] = [dict(a, design=dict(a["design"], **{key: "wrong"})), b]
            with self.subTest(key=key), self.assertRaises(ValueError):
                readings(runs)

    def test_incomplete_data(self):
        runs = dict(self.runs)
        cell = grid()[-1]
        runs[cell] = runs[cell][:1]
        with self.assertRaises(ValueError):
            build(runs)
        del runs[cell]
        with self.assertRaises(ValueError):
            build(runs)
        w = window_rows(self.runs)
        with self.assertRaises(ValueError):
            pairs(readings(self.runs), w+[w[3]])
