"""Synthetic clocks for three concurrent arms and serialized, verified saves."""

from copy import deepcopy
import unittest

from tools.residual.reader_rehearse_cost import (
    ARMS, ASSISTED, EXAMPLES, OFFSETS, SEEDS, US, WAVES, WINDOW, assigned, retention, tables, union_us,
)


def fixture():
    reports = {s: dict(seed=s, arms={}, histories=[]) for s in SEEDS}
    ledger = dict(runs=[], archives=[], failed=[])
    for w in WAVES:
        start = w*100*US
        for i, s in enumerate(SEEDS):
            name = assigned(s, w)
            ledger["runs"].append(dict(seed=s, arm=name, wave=w, start=start+i*US,
                                       end=start+(40+i)*US, audit=start+(45+2*i)*US,
                                       checked=start+(47+2*i)*US))
            snapshots = []
            for k, t in enumerate(ASSISTED):
                pin = f"{s*100+w*2+k:064x}"
                a = start+(51+4*i+2*k)*US
                snapshots.append(dict(offset=t, sha256=pin, seconds=1., size=365999991))
                ledger["archives"].append(dict(wave=w, seed=s, offset=t, sha256=pin,
                                               start=a, checked=a+2*US))
            rows = [dict(offset=t, train_s=t/1000, probe_s=.1) for t in OFFSETS]
            reports[s]["arms"][name] = dict(wave=w, snapshots=snapshots, rows=rows, peak=1000,
                                             timing=dict.fromkeys(("setup", "load", "split", "verify"), 1.),
                                             elapsed=38.)
            for metric in ("BA_strict", "AA_strict", "AB_strict", "BB_strict", "strict"):
                n = 1+i if metric == "BA_strict" else 9
                reports[s]["histories"].append(dict(arm=name, panel="fresh", metric=metric,
                                                     counts=[[0, 96-n], [(1 << len(OFFSETS))-2, n]]))
    return reports, ledger


class Cost(unittest.TestCase):
    def test_lost_returned_and_continuous(self):
        full = (1 << len(OFFSETS))-1
        gap = full ^ (1 << OFFSETS.index(WINDOW[1]))
        counts = [[0, 70], [1, 9], [gap, 7], [full-1, 6], [full, 4]]
        self.assertEqual(retention(counts), dict(initial=20, final=17, continuous=10, new=6,
                                                 initial_outside=16, returned=7))
        with self.assertRaises(ValueError):
            retention(counts[1:])

    def test_three_concurrent_arms(self):
        out = tables(*fixture())
        self.assertEqual(len(out["cost"]), 9)
        self.assertEqual([r["arm"] for r in out["cost"][:3]], list(ARMS))
        a = out["cost"][0]
        self.assertAlmostEqual(a["other"], 1.952)
        self.assertEqual((a["BA_new"], a["caller_new"], a["audit"]), (1, 9, 2))
        self.assertEqual(EXAMPLES, 417792)
        self.assertEqual(len(out["throughput"]), 4)
        for w in out["throughput"][:3]:
            self.assertEqual((w["concurrent_run_s"], w["audit_s"], w["archive_s"]), (42, 6, 12))
            self.assertEqual((w["wall_s"], w["uncovered_s"], w["BA_new"]), (63, 3, 6))
        all_runs = out["throughput"][-1]
        self.assertEqual(all_runs["wall_s"], 263)
        self.assertEqual(all_runs["examples_per_wall_s"], EXAMPLES*9/263)
        self.assertEqual(all_runs["BA_new_per_wall_s"], 18/263)
        self.assertEqual(all_runs["BA_n"], 864)

    def test_audits_may_touch_but_never_overlap(self):
        reports, wall = fixture()
        first, second = wall["runs"][:2]
        self.assertEqual(first["checked"], second["audit"])
        self.assertEqual(tables(reports, wall)["throughput"][0]["audit_s"], 6)
        second["audit"] -= 1
        with self.assertRaisesRegex(ValueError, "Overlapping audit"):
            tables(reports, wall)

    def test_failed_attempts_are_charged_once(self):
        reports, wall = fixture()
        for s in SEEDS:
            wall["failed"].append(dict(wave=1, seed=s, stage="launch", start=90*US, end=101*US))
        rows = tables(reports, wall)["throughput"]
        self.assertEqual((rows[1]["failed_attempts"], rows[1]["failed_extra_s"]), (3, 10))
        self.assertEqual((rows[1]["wall_s"], rows[-1]["wall_s"]), (73, 263))
        self.assertEqual(union_us([(20, 24), (4, 5), (21, 23), (24, 26)]), 7)

    def test_refuse_bad_receipts(self):
        data = fixture()
        for issue in ("identity", "copy", "timing", "partial", "collision", "check", "late",
                      "rotation", "duplicate", "probe", "gap", "false_wave", "count"):
            reports, wall = deepcopy(data)
            r = wall["runs"][0]
            arm = reports[SEEDS[0]]["arms"][ARMS[0]]
            if issue == "identity":
                wall["archives"][0]["sha256"] = "0"*64
            elif issue == "copy":
                wall["archives"][0]["start"] -= US
            elif issue == "timing":
                r["end"] = US
            elif issue == "partial":
                arm["snapshots"].pop(0)
            elif issue == "collision":
                wall["archives"][1]["start"] -= 1
            elif issue == "check":
                r["checked"] += US
            elif issue == "late":
                wall["archives"][5]["checked"] = 101*US
            elif issue == "rotation":
                r["arm"] = "swap"
            elif issue == "duplicate":
                wall["archives"].append(wall["archives"][0])
            elif issue == "probe":
                arm["rows"][0]["probe_s"] = 40
            elif issue == "gap":
                arm["rows"].pop(2)
            elif issue == "false_wave":
                r["wave"] = False
            elif issue == "count":
                wall["runs"].pop()
            with self.subTest(issue=issue), self.assertRaises(ValueError):
                tables(reports, wall)
