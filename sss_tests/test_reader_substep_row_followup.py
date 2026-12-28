"""Synthetic scoring and clock checks only. No additional training observations."""

import json
import unittest
from xml.etree import ElementTree

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_row_recovery import RECOVERY
from tools.residual.reader_substeps_row_chart import render
from tools.residual.reader_substeps_row_cost import audit, collect, endpoint_rates, jobs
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

    def test_endpoint_retention_charges_all_blocks_once(self):
        for end in RECOVERY.ends[1::2]:
            logs, grid = fixtures(end)
            clocks = audit(collect(logs, end), grid, end)
            for (_, _, step), block in grid.items():
                scores = block["rows"][-1]["scores"]
                scores["validation"] = scores["fresh"]
                for family, n in (("familiar", 1728), ("omitted", 576)):
                    cell = scores["fresh"]["native"]["cells"][family]
                    cell["membership"] = dict(n=n, strict=3 if step == end else 6)
            rows = list(endpoint_rates(clocks, grid, end))
            self.assertEqual(len(rows), 36)
            for row in rows:
                histories = 6 if row["arm"] == "all" else 3 if row["seed"] == "all" else 1
                blocks = histories*len(logs)//6
                self.assertEqual(row["positions"], blocks*9830400)
                self.assertEqual(row["retained"], 2*histories)
                self.assertEqual(row["groups"], (1728 if row["orders"] == "familiar" else 576)*histories)
                seconds = blocks*60-40 if histories == 6 else blocks*20
                self.assertEqual(row["elapsed"], seconds)
                self.assertEqual(row["retained_per_s"], 2*histories/seconds)
                self.assertEqual(row["retained_per_position"], 2*histories/(blocks*9830400))
            with self.assertRaises(ValueError):
                list(endpoint_rates(clocks[1:], grid, end))
            cell["change"]["lost"] += 1
            with self.assertRaises(ValueError):
                list(endpoint_rates(clocks, grid, end))
