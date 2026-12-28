"""Test an apparent plateau, the missing denominators and the order of crossings."""

from copy import deepcopy
from itertools import product
from unittest import TestCase

from sss_tests.test_reader_substep_lag_loss import histories
from tools.residual.reader_substeps_lag_link import (
    BEFORE, AFTER, FIRST, FLOORS, STEP, assemble, decompose, forecast, majority, partition,
)


def forecast_fixture():
    rows = []
    for panel, (n, k) in FLOORS.items():
        for step, d in ((BEFORE, 0), (AFTER, 1 if panel == "fresh" else -1)):
            rows.append(dict(seed=7613, panel=panel, orders="familiar", step=step, total=1728,
                             second=n+d, joint=k+max(d, 0)))
    return rows


class Link(TestCase):
    def test_flat_score(self):
        last = partition(1728, 174, 1726, 184, 184, 21)
        now = partition(1728, 174, 1728, 250, 250, 34)
        self.assertEqual((last["other_right"], now["other_right"]), (153, 140))
        self.assertEqual(decompose(last, now),
                         dict(original_delta=0, joint_delta=13, other_right_delta=-13, offset=13))
        self.assertAlmostEqual(now["pct_both_given_right"], 3400/174)
        self.assertAlmostEqual(now["pct_right_given_both"], 3400/250)
        self.assertNotEqual(now["both_wrong"], now["other_wrong"])

    def test_all_small_tables(self):
        for w, x, y, z in product(range(3), repeat=4):
            n = w+x+y+z
            if n:
                a = partition(n, w+y, w+x, w+x, w+x, w)
                self.assertEqual((a["joint"], a["both_wrong"], a["other_right"], a["other_wrong"]),
                                 (w, x, y, z))
                self.assertEqual(a["pct_both_given_right"] is None, w+y == 0)
                self.assertEqual(a["pct_right_given_both"] is None, w+x == 0)

    def test_impossible_intersection(self):
        for bad in ((10, 9, 9, 9, 9, 2), (10, 3, 1, 4, 3, 3),
                    (10, 3, 8, 6, 1, 1), (10, 2, 5, 6, 5, 3), (1, True, 1, 1, 1, 1)):
            with self.assertRaises(ValueError):
                partition(*bad)

    def test_majority_and_censoring(self):
        rows = [dict(step=FIRST+i*STEP, total=10, both=b, joint=j)
                for i, (b, j) in enumerate(((5, 5), (7, 4), (8, 6)))]
        self.assertEqual(majority(rows[:1])["result"], "neither_observed")
        self.assertEqual(majority(rows[:2])["result"], "locations_only")
        self.assertEqual(majority(rows)["lag_updates"], STEP)
        self.assertEqual(majority(rows[-1:])["result"], "same_reading")
        with self.assertRaises(ValueError):
            majority(rows[::2])

    def test_ties_are_visible(self):
        records = forecast_fixture()
        a, b = forecast(records)
        self.assertTrue(a["both_rose"])
        self.assertFalse(b["both_rose"])
        self.assertEqual((b["second_direction"], b["joint_direction"]), ("fall", "tie"))
        self.assertEqual(forecast(records[::-1]), [a, b])
        for wrong in (records[1:], records+records[:1], [dict(records[0], joint=33), *records[1:]]):
            with self.assertRaises(ValueError):
                forecast(wrong)

    def test_whole_cohort(self):
        runs = histories(AFTER)
        for name, (n, k) in FLOORS.items():
            old = runs[7613][-2]["rows"][-1]["scores"][name]["native"]["cells"]["familiar"]
            old["stages"][2]["native"][1] = n
            old["stages"][-1].update(exact=k, strict=k)
            old["membership"]["strict"] = k
            old["dependency"]["native"].update(both=dict(n=n, exact=k), second_miss=dict(n=1728-n, exact=0))
        original = deepcopy(runs)
        data = assemble(runs, AFTER)
        self.assertEqual(runs, original)
        self.assertEqual(len(data["readings"]), 18*((AFTER-FIRST)//STEP+1))
        self.assertEqual(len(data["crossings"]), 18)
        self.assertTrue(all(r["both_rose"] for r in data["forecast"]))
        with self.assertRaises(ValueError):
            assemble({7613: runs[7613]}, AFTER)
        runs[7614][0]["design"]["phase"] = 2
        with self.assertRaises(ValueError):
            assemble(runs, AFTER)
