"""Check the wall clock without assuming that three simultaneous jobs cost three spans."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.residual.reader_keep_effects import FORK, LENGTH, MASK
from sss_tests.test_reader_keep_tables import counts, fixture
from tools.residual.reader_keep_cost import (
    ASSISTED, EXAMPLES, SEEDS, SIDES, US, WAVES, assigned, components, emit, gain, receipts, tables, wall,
)


def branch():
    return dict(elapsed=5., rows=[dict(train_s=3., probe_s=.25)], restore_s=.5, split_s=.25, verify_s=.5)


def inputs():
    old = fixture()
    reports = deepcopy(old)
    book = dict(fetch=[], runs=[], failed=[], other=[])
    for report in reports.values():
        for name in ("histories", "cohistories"):
            for r in report[name]:
                r["counts"] = counts(r["counts"])
    for w in WAVES:
        t = w*100
        for i, s in enumerate(SEEDS):
            name = assigned(s, w)
            snapshots = []
            for j, offset in enumerate(ASSISTED):
                st = (t+2*i+j)*US
                snap = dict(offset=offset, size=37, sha256=f"{st:064x}")
                snapshots.append(snap)
                book["fetch"].append(dict(wave=w, seed=s, start=st, end=st+US, **snap))
            old[s]["arms"][name]["snapshots"] = snapshots
            book["runs"].append(dict(wave=w, seed=s, arm=name, start=(t+10+i)*US,
                                     end=(t+30+i)*US, audit=(t+32+i)*US, checked=(t+33+i)*US))
            reports[s]["arms"][name] = dict(wave=w, peak=123, elapsed=12., setup_s=1.,
                                             **{k: branch() for k in SIDES})
    book["failed"].append(dict(wave=0, stage="run", start=9*US, end=11*US))
    book["other"].append(dict(wave=0, stage="prefer", start=35*US, end=39*US))
    book["other"].append(dict(wave=1, stage="recode", start=150*US, end=156*US))
    return old, reports, book


class Cost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = inputs()

    def test_no_double_charging(self):
        out = tables(*self.data)
        self.assertEqual([len(out[k]) for k in ("cost", "dispatch", "throughput")], [18, 9, 4])
        acq = out["acquisition"]
        self.assertEqual(len(acq), 48)
        self.assertTrue(all(r["keep_s"] == 225. and r["net_per_keep_s"] == 0 for r in acq))
        self.assertEqual({r["metric"] for r in acq}, {"BA", "BA_strict", "path", "strict"})
        self.assertEqual({r["arm"] for r in acq if r["seed"] == "all"}, {"sham", "swap", "target"})
        first, _, _, total = out["throughput"]
        self.assertEqual((first["full_s"], first["concurrent_dispatch_s"], first["failed_extra_s"]),
                         (35., 22., 1.))
        self.assertEqual((total["full_s"], total["keep_s"], total["other_studies_s"]), (235., 225., 10.))
        self.assertEqual((total["archive_fetch_s"], total["audit_s"], total["gaps_s"]), (18., 9., 131.))
        self.assertEqual((total["prefer_s"], total["recode_s"]), (4., 6.))
        self.assertEqual(total["examples_per_wall_s"], 18*EXAMPLES/225)
        self.assertEqual(total["BA_strict_net"], 0)
        self.assertEqual(total["strict_net"], 0)
        with TemporaryDirectory() as d:
            root = Path(d)
            emit(out, True, root)
            emit(out, False, root)
            with self.assertRaises(ValueError):
                emit(out, True, root)
            (root/"keep-cost.csv").write_text("changed")
            with self.assertRaises(ValueError):
                emit(out, False, root)

    def test_align_initial_misses_and_both_late_readings(self):
        a, b = 1 << (LENGTH-2), 1 << (LENGTH-1)
        pairs = [(a, b, 10), (b, a, 10), (0, a+b, 12), (a+b, 0, 3),
                 (a+b, a+b, 1), (MASK, MASK, 60)]
        current = sorted([[off+(on << LENGTH), n] for off, on, n in pairs])
        prior = [[x << FORK, n] for x, n in [(0, 12), (a, 10), (b, 10), (a+b, 4), (MASK, 60)]]
        r = gain(current, prior, False)
        self.assertEqual(r, dict(eligible=36, discard=4, keep=13, both=1, discard_only=3,
                                 keep_only=12, neither=20, net=9))
        with self.assertRaises(ValueError):
            gain(current, prior, True)

    def test_distinguish_no_chance_to_gain_from_no_gains(self):
        for mask, eligible in ((0, 96), (MASK, 0)):
            r = gain([[mask+(mask << LENGTH), 96]], [[mask << FORK, 96]], True)
            self.assertEqual((r["eligible"], r["net"]), (eligible, 0))

    def test_retained_difference_is_signed(self):
        rows = [dict(branch=key, train_s=3., BA_strict_continuous=a, strict_continuous=b)
                for key, a, b in (("keep", 0, 95), ("discard", 2, 83))]
        rows.extend(dict(r, BA_strict_continuous=0, strict_continuous=0) for r in rows[:2]*2)
        out = wall(0, self.data[-1], rows)
        self.assertEqual((out["BA_strict_net"], out["strict_net"]), (-2, 12))
        self.assertEqual(out["strict_net_per_wall_s"], 12/35)

    def test_reject_wrong_source_and_clock(self):
        prior, reports, book = self.data
        for kind, change in (("fetch", dict(offset=True)), ("fetch", dict(size=13)),
                             ("fetch", dict(sha256="f"*64)), ("runs", dict(seed=False)),
                             ("runs", dict(end=11*US)), ("runs", dict(audit=22*US)),
                             ("other", dict(start=34*US)), ("other", dict(end=101*US)),
                             ("other", dict(wave=2)), ("failed", dict(stage="other"))):
            with self.subTest(kind=kind, change=change):
                bad = deepcopy(book)
                bad[kind][0].update(change)
                with self.assertRaises(ValueError):
                    receipts(prior, reports, bad)

    def test_no_silent_missing_sources(self):
        prior, reports, book = self.data
        for k in ("fetch", "runs"):
            bad = deepcopy(book)
            bad[k][-1] = bad[k][0]
            with self.assertRaises(ValueError):
                receipts(prior, reports, bad)
        with self.assertRaises(ValueError):
            components(dict(branch(), elapsed=4.))
