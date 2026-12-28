"""Synthetic scoring and clock checks only. No additional training observations."""

import json
import unittest
from xml.etree import ElementTree

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_row_recovery import RECOVERY
from tools.residual.reader_substeps_row_chart import render
from tools.residual.reader_substeps_row_cost import audit, collect, jobs
from tools.residual.reader_substeps_row_recovery import returns
from tools.residual.reader_substeps_row_report import ARMS, ENDS, ROOT, SEEDS, analyze
from .test_reader_substep_row_cost import fixtures
from .test_reader_substep_row_report import control_fixture


def tied_controls():
    """Give all layouts the existing original history, forcing exact ties."""
    grid = control_fixture(ENDS[-1])
    for seed in SEEDS:
        for step in RECOVERY.ends:
            orig = json.loads((ROOT/f"longer-{seed}-{step}.json").read_bytes())
            grid[seed, "original", step] = orig
            for arm in ARMS[1:]:
                design = dict(orig["design"], presentation=dict(batches="same", layouts=arm))
                grid[seed, arm, step] = dict(orig, sha256=digest([seed, arm, step]), design=design)
    return grid


class Followup(unittest.TestCase):
    def test_absolute_return_including_relapse(self):
        a, b, c, d = RECOVERY.ends
        x = returns(1722, 1264, {a: 1722, b: 1650})
        self.assertEqual((x["first_at_or_above"], x["later_below"], x["recovered"]), (a, str(b), None))
        for last, expected in ((1721, False), (1722, True), (1728, True)):
            result = returns(1722, 1264, {a: 1723, b: 1650, c: 1725, d: last})
            self.assertIs(result["recovered"], expected)
            self.assertEqual(result["change"], last-1264)
        self.assertFalse(returns(1722, 1264, {a: 1600, b: 1590, c: 1721, d: 1728})["recovered"])
        for points in ({a: 0, c: 0}, {b: 0, a: 0}, {a: 1729, b: 0}, {a: True, b: 0}):
            with self.assertRaises(ValueError):
                returns(1722, 1264, points)

    def test_disjoint_schedules(self):
        for n in (1, 3):
            end = RECOVERY.ends[n]
            self.assertFalse(set(jobs(end)) & set(jobs(ENDS[-1])))
            logs, grid = fixtures(end)
            self.assertEqual(len(audit(collect(logs, end), grid, end)), 6*(n+1))
            with self.assertRaises(ValueError):
                collect(fixtures(ENDS[n])[0], end)

    def test_complete_grid_only(self):
        grid = tied_controls()
        for n in (1, 3):
            end = RECOVERY.ends[n]
            partial = {k: v for k, v in grid.items() if k[-1] <= end}
            result = analyze(partial, end)
            self.assertEqual(len(result["periods"]), 36*(n+1))
            self.assertEqual(len(result["failures"]), 54*(n+1))
            self.assertEqual(len(result["recovery"]), 18)
            self.assertEqual(min(r["step"] for r in result["readings"]), RECOVERY.ends[0])
            chart = render(partial, end)
            ElementTree.fromstring(chart)
            self.assertNotIn("196,608", chart)
            self.assertIn(f"{end:,}", chart)
            if n == 1:
                self.assertNotIn("consistency", result)
                self.assertTrue(all(r["recovered"] is None for r in result["recovery"]))
            else:
                self.assertEqual(len(result["consistency"]), 6)
                self.assertTrue(all(r["ties"] == 2 and not r["positive"] for r in result["consistency"]))
            del partial[7612, "fixed", ENDS[-1]]
            with self.assertRaises(ValueError):
                analyze(partial, end)
