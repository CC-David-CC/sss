"""Exercise the paired report with synthetic contrasts and unchanged control scores."""

import json
import unittest

from sss.records import digest
from tools.residual.reader_substeps_row_report import (
    ARMS, ENDS, FORK, METRICS, ROOT, SEEDS, analyze, consistency, contrast, matched,
)


def control_fixture(end):
    """Reuse the original scores for every arm to force ties in the arithmetic only."""
    grid = {}
    for seed in SEEDS:
        base = json.loads((ROOT/f"lag-{seed}-{FORK}.json").read_bytes())
        grid[seed, "original", FORK] = base
        for step in ENDS:
            if step > end:
                break
            ref = json.loads((ROOT/f"longer-{seed}-{step}.json").read_bytes())
            grid[seed, "original", step] = ref
            for arm in ARMS[1:]:
                presentation = dict(batches="shared", first="common", layouts=arm)
                design = dict(ref["design"], presentation=presentation)
                grid[seed, arm, step] = dict(ref, design=design, sha256=digest([seed, step, arm]))
    return grid


class RowComparisons(unittest.TestCase):
    def test_against_both_controls(self):
        rows = {a: dict.fromkeys(METRICS, 6) for a in ARMS}
        rows["fixed"]["order_both"] = 3
        rows["varying"].update(order_both=5, key_both=4)
        out = contrast(rows)
        self.assertEqual(out["fixed_minus_original_order_both"], -3)
        self.assertEqual(out["varying_minus_original_order_both"], -1)
        self.assertEqual(out["varying_minus_fixed_order_both"], 2)
        self.assertTrue(out["varying_minus_fixed_tradeoff"])
        self.assertFalse(out["varying_minus_original_tradeoff"])
        del rows["fixed"]
        with self.assertRaises(ValueError):
            contrast(rows)

    def test_consistent_requires_both_late_readings(self):
        for pair in ([0, 3], [-2, 7], [5, 0], [5, -2]):
            self.assertFalse(consistency(pair)["positive"])
        self.assertEqual(consistency([0, 0])["ties"], 2)
        self.assertTrue(consistency([1, 2])["positive"])
        with self.assertRaises(ValueError):
            consistency([5])

    def test_interim(self):
        grid = control_fixture(ENDS[1])
        out = analyze(grid, ENDS[1])
        self.assertEqual(len(out["readings"]), 108)
        self.assertEqual(len(out["controls"]), 108)
        self.assertEqual(len(out["gates"]), 18)
        self.assertNotIn("consistency", out)
        self.assertEqual({r["total"] for r in out["readings"]}, {576, 768, 1728, 2304})
        self.assertEqual({r["varying_minus_fixed_order_both"] for r in out["comparisons"]}, {0})
        a, b, c = [grid[7612, arm, ENDS[0]]["design"] for arm in ARMS]
        for key in ("restart", "order", "parent", "composition"):
            with self.assertRaises(ValueError):
                matched((a, b, dict(c, **{key: "changed"})), ENDS[0])
        with self.assertRaises(ValueError):
            matched((a, b, b), ENDS[0])
        del grid[7613, "fixed", ENDS[0]]
        with self.assertRaises(ValueError):
            analyze(grid, ENDS[1])

    def test_final(self):
        grid = control_fixture(ENDS[-1])
        out = analyze(grid, ENDS[-1])
        self.assertEqual(len(out["consistency"]), 6)
        self.assertTrue(all(r["ties"] == 2 and not r["positive"] for r in out["consistency"]))
        self.assertEqual(len(out["comparisons"]), 72)
        grid[7614, "varying", ENDS[-1]] = grid[7614, "fixed", ENDS[-1]]
        with self.assertRaises(ValueError):
            analyze(grid, ENDS[-1])
