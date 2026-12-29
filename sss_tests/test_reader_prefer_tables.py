"""Tests on complete synthetic confidence panels, independent of the live state verifier."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.reader_substeps import panels
from sss_tests.test_reader_prefer import fixture
from tools.residual.reader_prefer import measure
from tools.residual.reader_prefer_summary import PHASES, TOTALS, emit, summarize
from tools.residual.reader_prefer_tables import (
    ARMS, DOMAIN, SEEDS, SPLITS, STEPS, benchmark, choice_counts, contrast, tables,
)


def reports(panel):
    def pair(seed, arm):
        return [dict(seed=seed, arm=arm, step=t, offset=t-49152, peak=123, elapsed=11.5,
                     scores=dict.fromkeys(SPLITS, panel), timing=dict.fromkeys(PHASES, 1.0))
                for t in STEPS]
    return {s: dict(seed=s, arms={a: pair(s, a) for a in ARMS}) for s in SEEDS}


def only(rows, **keys):
    result, = [r for r in rows if all(r[k] == v for k, v in keys.items())]
    return result


class Effects(unittest.TestCase):
    def test_ties_are_separate_when_just_one_is_correct(self):
        rows = [[-1, 1, 0, 2], [-1, 2, 0, 7], [0, 1, 0, 9], [0, 2, 0, 53],
                [1, 0, 0, 10], [1, 0, 1, 6], [1, 3, 1, 9]]
        c = choice_counts(rows)
        self.assertEqual(c["choose_right"], 2)
        self.assertEqual(c["choose_wrong"], 7)
        self.assertEqual((c["tied_right"], c["tied_wrong"]), (9, 53))
        self.assertEqual((c["stay"], c["tie"], c["exchange"]), (9, 62, 25))
        self.assertEqual((c["identical"], c["different_wrong"], c["same_wrong"]), (15, 10, 6))

    def test_signed_mean_and_top_gaps(self):
        a = benchmark([5, 6, 8, 4, 8, 6, 7], 6, 8)
        self.assertEqual((a["gap_sum"], a["count"], a["top_gap"], a["headroom"]), (-2, 7, -2, 2))
        self.assertEqual((a["better"], a["tied"], a["worse"]), (2, 2, 3))

    def test_positive_net_can_hide_six_losses(self):
        v = contrast(63, 31, 25)
        self.assertEqual((v["gap"], v["lost"], v["gained"], v["neither"]), (32, 6, 38, 27))


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pairs = panels()["fresh"][:8]

        def isolated(table, key, _):
            rare = table == key == 0
            return not rare, rare, int(rare), int(not rare)
        cls.specific = measure(*fixture(pairs, isolated))
        cls.bias = measure(*fixture(pairs, lambda *_: (False, True, 1, 0)))
        cls.harm = measure(*fixture(pairs, lambda *_: (True, False, 1, 0)))

    def test_one_selective_choice_can_pass_both_checks(self):
        out = summarize(reports(self.specific))
        self.assertEqual({k: len(v) for k, v in out.items()}, TOTALS)
        self.assertTrue(all(g["improved_all"] == g["specific_all"] == 1 for g in out["gates"]))
        self.assertTrue(all(not g["harm_either"] and g["specific_both"] for g in out["snapshots"]))
        first = dict(seed=SEEDS[0], arm=ARMS[0], panel=SPLITS[0], step=STEPS[0], program="BA")
        h = only(out["choices"], **first)
        self.assertEqual((h["direct_only"], h["global_only"], h["exchange"]), (95, 1, 1))
        r = only(out["pairs"], **first, metric="exact", reference="direct")
        self.assertEqual((r["prefer"], r["other"], r["gained"], r["lost"]), (96, 95, 1, 0))
        for axis, num in (("table", 7), ("key", 11)):
            g = only(out["controls"], **first, metric="exact", axis=axis)
            self.assertEqual((g["strongest"], g["top_gap"], g["gap_sum"]), (94, 2, 2*num))
            p = only(out["rotations"], **first, metric="exact", axis=axis, shift=num)
            self.assertEqual((p["gained"], p["lost"], p["neither"]), (2, 0, 0))

    def test_spelling_bias_can_win_every_comparison_but_tie_controls(self):
        out = tables(dict.fromkeys(DOMAIN, self.bias))
        for v in out["snapshots"]:
            self.assertEqual((v["improved_both"], v["specific_both"], v["harm_either"]), (1, 0, 0))
        self.assertTrue(all(r["tied"] == r["count"] and not r["headroom"] for r in out["controls"]))

    def test_one_bad_panel_prevents_a_universal_claim(self):
        x = reports(self.specific)
        x[SEEDS[2]]["arms"]["target"][1]["scores"]["validation"] = self.harm
        out = summarize(x)
        cutoff = only(out["gates"], arm="target", step=STEPS[0])
        later = only(out["gates"], arm="target", step=STEPS[1])
        self.assertEqual((cutoff["specific"], cutoff["familiar_harm"]), (6, 0))
        self.assertEqual((later["improvement"], later["specific"], later["familiar_harm"]), (5, 5, 1))
        one = only(out["decisions"], familiar_harm=1)
        self.assertEqual((one["exact_lower"], one["strict_lower"], one["strict_lost"]), (3, 3, 288))
        result = only(out["snapshots"], arm="target")
        self.assertEqual((result["harm_both"], result["harm_either"], result["improved_both"]), (0, 1, 0))
        self.assertEqual(only(out["snapshots"], arm="sham")["improved_both"], 1)

    def test_order_is_irrelevant_except_within_a_pair(self):
        rev = dict.fromkeys(reversed(DOMAIN), self.specific)
        self.assertEqual(tables(rev), tables(dict.fromkeys(DOMAIN, self.specific)))
        rev.pop(DOMAIN[0])
        with self.assertRaisesRegex(ValueError, "schedule"):
            tables(rev)
        x = reports(self.specific)
        x[SEEDS[0]]["arms"]["sham"].reverse()
        with self.assertRaisesRegex(ValueError, "snapshot"):
            summarize(x)

    def test_missing_cost_state_or_panel(self):
        for change in (lambda r: r["scores"].pop("fresh"), lambda r: r.update(peak=False),
                       lambda r: r["timing"].update(validation_global=float("inf")),
                       lambda r: r.update(offset=0), lambda r: r.update(elapsed=4.5)):
            x = reports(self.specific)
            change(x[SEEDS[0]]["arms"]["sham"][0])
            with self.assertRaises(ValueError):
                summarize(x)
        x = reports(self.specific)
        x[SEEDS[-1]]["arms"]["swap"].pop()
        with self.assertRaisesRegex(ValueError, "snapshot"):
            summarize(x)

    def test_per_state_cost_not_duplicated_across_queries(self):
        x = reports(self.specific)
        out = summarize(x)
        for c in out["cost"]:
            self.assertEqual((c["direct_seconds"], c["global_seconds"], c["score_seconds"]), (2, 2, 2))
        self.assertEqual(sum(r["elapsed"] for r in out["cost"]), 207)

    def test_export_replay_damaged_and_existing_output(self):
        out = summarize(reports(self.specific))
        with TemporaryDirectory() as name:
            directory = Path(name)
            p = directory/"prefer-gates.csv"
            p.write_bytes(b"old")
            with self.assertRaisesRegex(ValueError, "Existing"):
                emit(out, True, directory)
            self.assertEqual(list(directory.iterdir()), [p])
            self.assertEqual(p.read_bytes(), b"old")
            p.unlink()
            emit(out, True, directory)
            reordered = json.loads(json.dumps(self.specific, sort_keys=True))
            emit(summarize(reports(reordered)), False, directory)
            for k, n in TOTALS.items():
                self.assertEqual(len((directory/f"prefer-{k}.csv").read_bytes().splitlines()), 1+n)
            p.write_bytes(b"broken")
            with self.assertRaisesRegex(ValueError, "Different prefer-gates"):
                emit(out, False, directory)
