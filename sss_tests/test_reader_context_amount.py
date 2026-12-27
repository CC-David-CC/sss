"""Check paired eligibility, denominators and failure cases without a ML dependency."""

from copy import deepcopy
import unittest
import xml.etree.ElementTree as ET

from tools.residual.reader_context_amount import (
    CORE, chart, cohort, pool, read, render, report, series, skill,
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
