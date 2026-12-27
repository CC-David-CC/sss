"""Check paired eligibility, denominators and failure cases without a ML dependency."""

from copy import deepcopy
from math import log
import unittest
import xml.etree.ElementTree as ET

from tools.residual.reader_context_amount import (
    CORE, chart, cohort, pool, read, render, report, series, skill, saved_bits, information, prefix_effect,
)
from sss_tests.test_reader_context_depth_report import ROOT, fixture


def controls():
    run = fixture()
    grid = {(7612, arm): run for arm in CORE}
    grid[7613, CORE[0]] = deepcopy(run)
    grid[7613, CORE[0]]["rows"][-1]["fresh"]["exact"] = 0
    return grid


class ContextAmount(unittest.TestCase):
    def test_matched_only(self):
        grid = controls()
        self.assertEqual(cohort(grid), (7612,))
        self.assertEqual(pool(grid, CORE[0], "related")[0], 1152)
        self.assertIsNone(pool(grid, "grouped-open2", "related"))
        for arm in CORE[1:]:
            grid[7613, arm] = grid[7612, arm]
        self.assertEqual(cohort(grid), (7612, 7613))
        ref = grid[7612, CORE[0]]["rows"][-1]["probes"]
        for panel in ("related", "unrelated"):
            full, seq = pool(grid, CORE[0], panel)
            self.assertEqual(full, 1152)
            self.assertEqual(seq, [2*ref[panel+str(i) if i else "none"]["exact"] for i in range(8)])
        self.assertIn("Full out of 2,304. Columns 0 through 7 out of 192.", report(grid, {}))
        self.assertEqual(skill(96), 0)
        self.assertEqual(skill(1152), 100)
        self.assertLess(skill(0), 0)

    def test_no_matches(self):
        grid = {(7612, CORE[0]): fixture()}
        self.assertFalse(cohort(grid))
        self.assertIsNone(pool(grid, CORE[0], "unrelated"))
        self.assertIn("pending a seed", report(grid, {}))
        ET.fromstring(chart(grid))
        single, location, intervention = series(grid, {}, 7612, CORE[0])
        self.assertIn("6,144 / 6144.0", single)
        self.assertIn("Pending", intervention)
        self.assertIn("|0|1152|0|1152|0|", location)

    def test_same_seed_rule_for_intermediate_widths(self):
        grid = controls()
        grid[7612, "grouped-open2"] = grid[7612, CORE[0]]
        self.assertIsNotNone(pool(grid, "grouped-open2", "related"))
        for arm in CORE[1:]:
            grid[7613, arm] = grid[7612, arm]
        self.assertIsNone(pool(grid, "grouped-open2", "related"))
        self.assertIn("|Same table · 2|Pending|", report(grid, {}))
        self.assertNotIn("Pending", series(grid, {}, 7613, CORE[0])[0])
        self.assertIn("Pending", series(grid, {}, 7613, CORE[0])[2])
        del grid[7613, CORE[0]]
        self.assertEqual(cohort(grid), (7612,))
        self.assertIsNotNone(pool(grid, "grouped-open2", "related"))

    def test_answer_information_units(self):
        self.assertAlmostEqual(saved_bits(log(12)/2, 2), 0.)
        self.assertAlmostEqual(saved_bits(log(12)), 0.)
        self.assertAlmostEqual(saved_bits(log(6)/2, 2), 1.)
        self.assertAlmostEqual(saved_bits(log(24)), -1.)
        self.assertAlmostEqual(saved_bits(0), log(12)/log(2))
        for a in (float("nan"), float("inf"), -1):
            with self.assertRaises(ValueError):
                saved_bits(a)
        grid = {(7612, CORE[0]): fixture()}
        row = grid[7612, CORE[0]]["rows"][-1]
        row["answer_loss"] = log(6)/2
        row["practice"]["symbol_nll"] = log(3)
        row["fresh"]["symbol_nll"] = log(24)
        self.assertTrue(information(grid)[-2].endswith(
            "|0.89588|+1.0000|1.09861|+2.0000|3.17805|-1.0000|"))
        row["step"] -= 1
        with self.assertRaises(ValueError):
            information(grid)

    def test_prefix_effect(self):
        grid = controls()
        arm = CORE[0]
        for other in CORE:
            grid[7613, other] = deepcopy(grid[7612, other])
        for seed in (7612, 7613):
            row = grid[seed, arm]["rows"][-1]
            row["probes"] = {
                "none": dict(count=96, exact=33, symbol_nll=log(8)),
                "unrelated2": dict(count=96, exact=38, symbol_nll=log(2)),
                "related2": dict(count=96, exact=33, symbol_nll=log(4)),
            }
            row["pairs"] = {
                "none->related2": dict(kept=30, gained=3, lost=3, neither=60),
                "unrelated2->related2": dict(kept=32, gained=1, lost=6, neither=57),
            }
        gain, loss, bits = prefix_effect(grid, arm, 2)
        self.assertEqual((gain, loss), (6, 6))
        self.assertAlmostEqual(bits, 1.)
        gain, loss, bits = prefix_effect(grid, arm, 2, matched=True)
        self.assertEqual((gain, loss), (2, 12))
        self.assertAlmostEqual(bits, -1.)
        grid[7613, arm]["rows"][-1]["probes"]["related2"]["symbol_nll"] = log(16)
        self.assertAlmostEqual(prefix_effect(grid, arm, 2)[2], 0.)
        self.assertIsNone(prefix_effect(grid, "grouped-open2", 2))
        for bad in (0, 8, True, 2.5):
            with self.assertRaises(ValueError):
                prefix_effect(grid, arm, bad)
        row["pairs"]["none->related2"]["lost"] -= 1
        with self.assertRaises(ValueError):
            prefix_effect(grid, arm, 2)

    def test_replay(self):
        path = ROOT/"amount-rtx-12288"
        if path.exists():
            render(path)
        if (ROOT/"interventions-rtx-12288").exists():
            grid, records = read(ROOT)
            ET.fromstring(chart(grid))
            text = report(grid, records)
            self.assertIn("standalone census", text)
            self.assertEqual(text.count("](../interventions-rtx-12288/"), 1+len(records))
            for row in text.splitlines():
                if row.startswith("|"):
                    self.assertIn(row.count("|"), (9, 10, 11))


if __name__ == "__main__":
    unittest.main()
