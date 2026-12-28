"""Paired comparisons across all four combinations of body and output."""

from copy import deepcopy
from functools import lru_cache
from itertools import product
import unittest

from sss_tests.test_reader_output import sham
from tools.residual.reader_output import verify
from tools.residual.reader_output_contrasts import CELLS, N, SEEDS, contrast, decision, tables, transition


class OutputContrasts(unittest.TestCase):
    def test_directions_and_interaction(self):
        for pp, pc, cp, cc in product((0, 1, N//2, N), repeat=4):
            c = contrast(dict(PP=pp, PC=pc, CP=cp, CC=cc))
            self.assertEqual(c["cp_minus_cc"]+cc, cp)
            self.assertEqual(c["pp_minus_pc"]+pc, pp)
            self.assertEqual(c["cp_minus_pc"], c["cp_minus_cc"]-c["pc_minus_cc"])
            self.assertEqual(c["change_in_output_effect"], c["pc_minus_cc"]-c["pp_minus_cp"])
            self.assertEqual(c["pp_minus_pc"]+c["pc_minus_cc"], pp-cc)
            self.assertEqual(c["pp_minus_cp"]+c["cp_minus_cc"], pp-cc)

    def test_two_opposite_explanations_for_identical_endpoints(self):
        for child_with_old, parent_with_new, gain in [(N, 0, N), (0, N, 0)]:
            q = contrast(dict(PP=N, PC=parent_with_new, CP=child_with_old, CC=0))
            self.assertEqual(q["cp_minus_cc"], gain)
            self.assertEqual(q["pp_minus_pc"], gain)
            self.assertEqual(q["change_in_output_effect"], 0)

    def test_equal_totals_can_hide_full_turnover(self):
        for k in range(7):
            r = transition(6, 6, dict(kept=k, lost=6-k, gained=6-k))
            self.assertEqual(r["net"], 0)
            self.assertEqual(r["neither"], N-12+k)
            self.assertEqual(r["same_successes"], int(k == 6))

    def test_impossible_squares_and_overlaps(self):
        square = dict.fromkeys(CELLS, 0)
        for override in [dict(CP=-1), dict(CC=True), dict(PP=N+1), dict(PC=0.), dict(extra=1)]:
            with self.assertRaises(ValueError):
                contrast({**square, **override})
        del square["PP"]
        with self.assertRaises(ValueError):
            contrast(square)
        for row in [dict(kept=0, lost=N, gained=N), dict(kept=N, lost=0, gained=1),
                    dict(kept=N, lost=0), dict(kept=N, lost=False, gained=0)]:
            with self.assertRaises(ValueError):
                transition(N, N, row)


@lru_cache
def examples():
    """Repeat each matched output unchanged. No actual crossed results enter the fixture."""
    return {seed: verify(sham(seed)) for seed in SEEDS}


def fixture():
    return deepcopy(examples())


class Counting(unittest.TestCase):
    def test_every_program_and_paired_control(self):
        out = tables(fixture())
        self.assertEqual(len(out["counts"]), 24)
        self.assertEqual(len(out["keys"]), 48)
        self.assertEqual(len(out["decisions"]), 6)
        self.assertTrue(all(d["advantage"] == 0 for d in out["decisions"]))
        self.assertEqual(len(out["paths"]), 576)
        self.assertEqual(len(out["pairs"]), 576)
        self.assertEqual({(r["start"], r["end"]) for r in out["pairs"]}, {("PP", "PC"), ("CC", "CP")})
        for r in out["pairs"]:
            self.assertEqual(r["same_successes"], 1)
            self.assertEqual(r["kept"], r["before"])
            self.assertEqual(r["kept"], r["after"])
        self.assertEqual(sum(r["metric"] == "direct_path" for r in out["differences"]), 6)
        self.assertFalse(any(r["change_in_output_effect"] for r in out["differences"]))

    def test_incomplete_or_wrong_donor(self):
        for key in ("body", "readout"):
            grid = fixture()
            grid[7613]["cells"]["PC"][key] = "wrong"
            with self.assertRaises(ValueError):
                tables(grid)
        grid = fixture()
        del grid[7614]["cells"]["CC"]
        with self.assertRaises(ValueError):
            tables(grid)
        del grid[7614]
        with self.assertRaises(ValueError):
            tables(grid)

    def test_must_keep_body_and_compare_to_diagonal(self):
        grid = fixture()
        q = grid[7612]["cells"]["CP"]["scores"]["fresh"]
        q["operations"]["B"]["self"]["row"] -= 1
        with self.assertRaisesRegex(ValueError, "row count"):
            tables(grid)
        q["operations"]["B"]["self"]["row"] += 1
        arm = q["programs"]["BA"]["arms"]["self_full"]
        arm["change"]["strict"]["gained"] += 1
        with self.assertRaisesRegex(ValueError, "paired transition"):
            tables(grid)
        del arm["change"]
        with self.assertRaisesRegex(ValueError, "direction"):
            tables(grid)

    def test_both_outcomes_must_beat_both_controls(self):
        for c, s, t, u in product((0, 5, 7), repeat=4):
            counts = dict(CP=dict(direct_path=8, direct_group=5, toggled_path=2+t, toggled_group=t),
                          CC=dict(direct_path=1+c+s, direct_group=c),
                          PP=dict(direct_path=N, direct_group=N-u))
            result = decision(counts)
            self.assertEqual(result["advantage"], int(8 > 1+c+s and 5 > c and 8 > 2+t and 5 > t))
            self.assertEqual(result["strict_short_of_pp"], N-u-5)
