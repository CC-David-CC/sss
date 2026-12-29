"""Compare two ways to name a request without confusing paired edits with locations."""

from copy import deepcopy
import unittest

from tools.residual.reader_rehearse_assistance import (
    CUT, EDITS, END, N, SPLITS, TIMES, bar, controls, references96, summary, tables, transfer,
)
from sss.suites.ascii_school.reader_substeps import SEEDS


def cases():
    def edits(n):
        return {e: dict(both=n, flips=0 if e in ("order", "alternative") else n) for e in EDITS[1:]}

    def cell():
        # The two measurements may agree on 50 originals and only 20 strict groups.
        return dict(direct_rows_and_exact=26,
                    to_ab=dict(exact=80, strict=55, first=90, second=90, both_rows=84, rows_and_exact=73,
                               edits=edits(70),
                               paired=dict(exact=dict(kept=50, lost=10, gained=30),
                                           strict=dict(kept=20, lost=10, gained=35))))

    def task():
        base = dict(exact=60, strict=30, first_row=72, second_row=58, joint=40, three=39, edits=edits(45))
        return dict(AA={}, AB={}, BB={}, BA=base)

    def arm():
        return dict(rows=[dict(offset=t, native={p: task() for p in SPLITS},
                               assisted={p: cell() for p in SPLITS} if t in (CUT, END) else {})
                          for t in TIMES])

    result = {}
    for p in SPLITS:
        ref = references96()[p, "direct"]
        result[p] = {"BA": {k: {m: v[k] for m, v in ref.items()} for k in ("original", "strict")}}
    return {s: dict(seed=s, controls=deepcopy(result), arms={a: arm() for a in ("sham", "target", "swap")})
            for s in SEEDS}


class Caller(unittest.TestCase):
    def test_exact_rule_can_fail_every_group(self):
        for p in SPLITS:
            row = next(r for r in controls() if r["method"] == "fixed" and r["panel"] == p and r["policy"] == "to_ab")
            self.assertEqual((row["original"], row["strict"]), (96, 0))
            self.assertEqual(bar(p, "to_ab"), 3 if p == "fresh" else 2)

    def test_locations_are_not_three_views(self):
        out = tables(cases())
        self.assertEqual(len(out["caller"]), 72)
        self.assertEqual(len(out["edits"]), 360)
        self.assertEqual({r["offset"] for r in out["rewrites"]}, {CUT, END})
        for r in out["caller"]:
            self.assertEqual(r["rows_and_exact"], 26 if r["policy"] == "direct" else 73)
        for r in out["rewrites"]:
            self.assertEqual(r["net"], r["gained"]-r["lost"])
            self.assertEqual(r["net"], 25 if r["metric"] == "strict" else 20)
            self.assertEqual(r["kept"]+r["gained"]+r["lost"]+r["neither"], N)

    def test_disallow_hidden_missing_or_inconsistent_counts(self):
        for broken in ("early", "missing", "joint", "overlap", "flip", "lost", "control", "unexpected"):
            report = cases()
            r = report[7613]
            rows = r["arms"]["swap"]["rows"]
            x = rows[-1]["assisted"]["fresh"]
            if broken == "early":
                rows[0]["assisted"] = x
            elif broken == "missing":
                del x["direct_rows_and_exact"]
            elif broken == "joint":
                x["direct_rows_and_exact"] = 41
            elif broken == "overlap":
                x["to_ab"]["rows_and_exact"] = 67
            elif broken == "flip":
                x["to_ab"]["edits"]["order"]["flips"] = 27
            elif broken == "lost":
                x["to_ab"]["paired"]["strict"]["lost"] = 0
            elif broken == "control":
                r["controls"]["validation"]["BA"]["strict"]["solver"] = 95
            else:
                x["to_ab"]["new"] = 1
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                tables(report)


class Transfers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from sss_tests.test_reader_rehearse_verify import example
        from tools.residual.reader_rehearse import check
        from tools.residual.reader_rehearse_timeline import tables as timeline

        args = example()
        r = check(*args)
        baseline = cases()[7612]["controls"]
        reports = {s: dict(r, seed=s, controls=baseline) for s in SEEDS}
        cls.output = summary(reports)
        cls.milestones = timeline(reports)["milestones"]

    def test_same_starts_required_on_both_milestones(self):
        # Both individual readings can be above 90% without the same starts succeeding.
        hits = deepcopy(self.milestones)
        for v in hits:
            if v["metric"] == "strict" and v["arm"] == "target" and v["panel"] == "fresh":
                v.update(at_12288=91, at_24576=91, shared=86, lost=5, gained=5, neither=0, at_90=0)
        rows = transfer(hits, self.output["caller"])
        self.assertEqual(len(rows), 72)
        for r in rows:
            veto = r["interface"] == "external" and r["arm"] == "target"
            self.assertEqual(r["all_six"], int(not veto))
            self.assertEqual(r["passed"], int(not veto or r["panel"] != "fresh"))
            self.assertEqual(r["first"] == r["last"], r["interface"] == "assisted")

    def test_last_assisted_reading_cannot_repair_first(self):
        policies = deepcopy(self.output["caller"])
        for r in policies:
            if (r["policy"], r["offset"], r["seed"]) == ("to_ab", CUT, 7613):
                r["strict"] = 86 if r["arm"] == "swap" else 87
        rows = transfer(self.milestones, policies)
        for r in rows:
            veto = (r["interface"], r["last"], r["arm"]) == ("assisted", CUT, "swap")
            self.assertEqual(r["all_six"], int(not veto))
        policies.pop()
        with self.assertRaises(ValueError):
            transfer(self.milestones, policies)

    def test_cross_check_original_and_strict_intersections(self):
        r = cases()
        pair = r[7614]["arms"]["sham"]["rows"][-1]["assisted"]["fresh"]["to_ab"]["paired"]
        # Only 80 starts get either original right. 85 cannot get a whole group.
        pair["exact"].update(kept=60, lost=0, gained=20)
        pair["strict"].update(kept=0, lost=30, gained=55)
        with self.assertRaises(ValueError):
            tables(r)

    def test_disallow_crossed_controls(self):
        rows = deepcopy(self.output["caller"])
        next(r for r in rows if r["policy"] == "direct" and r["offset"] == CUT)["strict"] -= 1
        with self.assertRaises(ValueError):
            transfer(self.milestones, rows)
