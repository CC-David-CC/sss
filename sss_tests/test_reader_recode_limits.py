"""Prove the bounds on small enumerated sets and check real table geometry."""

from copy import deepcopy
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_recode_limits import (
    ARMS, N, SEEDS, SIZES, SPLITS, START, TIMES, bounds, contrast, counts, emit, permutation, tables,
)


def panel(bk=90, bv=80, ak=60, av=50, kv=48, vv=46):
    def op(k, v):
        return dict(self=dict(full=dict(correct=k, exact=k, in_range=k, stop=N)),
                    value=dict(symbol=v, exact=v, in_range=N, stop=N))
    r = dict(self_full=dict(n=N, first=bk, both=kv), value=dict(n=N, first=bv, both=vv),
             true=dict(both=av))
    return dict(operations=dict(B=op(bk, bv), A=op(ak, av)), programs=dict(BA=dict(arms=r)))


def example():
    p = panel()
    rows = [dict(offset=t, step=t+START, scores=dict.fromkeys(SPLITS, p)) for t in TIMES]
    return {s: dict(seed=s, arms={a: dict(rows=list(rows)) for a in ARMS}) for s in SEEDS}


class Limits(unittest.TestCase):
    def test_permutation_on_both_panels(self):
        for data in subset(panels()).values():
            permutation(data)
            for bad in (data[:7], data[:1]*8, [(t, t) for t, _ in data]):
                with self.assertRaises(ValueError):
                    permutation(bad)

    def test_bounds_attained_for_every_small_population(self):
        for n in range(1, 7):
            for a, b in product(range(n+1), repeat=2):
                first = set(range(a))
                hits = [len(first.intersection(other)) for other in combinations(range(n), b)]
                self.assertEqual(bounds(a, b, n), (min(hits), max(hits)))

    def test_invalid_totals(self):
        for x in (True, -1, N+1, 0.0):
            for pair in ((x, N), (N, x)):
                with self.assertRaises(ValueError):
                    bounds(*pair)

    def test_wrong_field_and_incorrect_identity_are_separate(self):
        p = panel()
        p["operations"]["A"]["self"]["full"].update(in_range=75, correct=64, stop=90)
        r = counts(p)
        self.assertEqual((r["ak"], r["ak_outside"], r["ak_wrong"], r["ak_unstopped"]),
                         (60, 21, 11, 4))
        self.assertEqual((r["av_outside"], r["av_wrong"]), (0, 46))
        self.assertEqual((r["kv"], r["vv"]), (48, 46))
        self.assertEqual((r["kk_min"], r["kk_max"]), (54, 60))
        self.assertEqual((r["vk_min"], r["vk_max"]), (44, 60))
        self.assertEqual((r["kv_minus_vk_min"], r["kv_minus_vk_max"]), (-12, 4))

    def test_reject_impossible_reference(self):
        for p in (panel(kv=43), panel(kv=51), panel(vv=33), panel(vv=51)):
            with self.assertRaises(ValueError):
                counts(p)
        p = panel()
        p["operations"]["B"]["self"]["full"]["stop"] = 89
        with self.assertRaises(ValueError):
            counts(p)
        p = panel()
        p["programs"]["BA"]["arms"]["true"]["both"] += 1
        with self.assertRaises(ValueError):
            counts(p)

    def test_direction_when_both_separate(self):
        a = counts(panel(96, 0, 0, 96, 96, 0))
        b = counts(panel(0, 96, 96, 0, 0, 0))
        v = contrast(a, b)
        self.assertEqual((v["forced"], v["possible"]), (1, 1))
        self.assertEqual((v["interaction_min"], v["interaction_max"]), (192, 192))
        self.assertEqual(contrast(b, a)["possible"], 0)

    def test_positive_interaction_alone_is_insufficient(self):
        a = counts(panel(96, 0, 0, 96, 96, 0))
        b = counts(panel(96, 96, 96, 96, 96, 96))
        v = contrast(a, b)
        self.assertEqual((v["interaction_min"], v["forced"], v["possible"]), (96, 0, 0))
        unknown = counts(panel())
        v = contrast(unknown, unknown)
        self.assertEqual((v["forced"], v["possible"]), (0, 1))

    def test_complete_schedule_required(self):
        x = example()
        self.assertEqual({k: len(v) for k, v in tables(x).items()}, SIZES)
        for change in (lambda a: a.pop(SEEDS[0]), lambda a: a[SEEDS[0]]["arms"].pop("sham"),
                       lambda a: a[SEEDS[-1]]["arms"]["target"]["rows"].reverse()):
            y = deepcopy(x)
            change(y)
            with self.assertRaises(ValueError):
                tables(y)

    def test_verified_export_only(self):
        out = tables(example())
        with TemporaryDirectory() as d:
            root = Path(d)
            emit(out, True, root)
            emit(out, False, root)
            with self.assertRaisesRegex(ValueError, "Existing"):
                emit(out, True, root)
            (root/"recode-limits.csv").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Changed"):
                emit(out, False, root)
