import unittest

from tools.residual.structured_rebinding import (
    comparisons, count_checks, intervals, observations, schedule, validate_effects,
)


class Rebinding(unittest.TestCase):
    def test_timing(self):
        def row(t, n):
            return dict(elapsed=t, groups=[1]*n+[0]*(48-n), groups_change=dict(retained=n))
        a = [row(t, 4) for t in (100, 200, 400)]
        b = [row(t, 1) for t in (150, 320, 450)]
        self.assertFalse(observations(b, 300))
        values = comparisons(dict(order=a, replay=b))
        result = values["order-replay"]
        self.assertIsNone(result["300"])
        self.assertEqual(result["end"]["delta"], 3)
        self.assertEqual(result["end"], result["600"])
        arms = dict(order=dict(rows=a), replay=dict(rows=b))
        validate_effects(arms, values)
        result["600"]["lost"] += 1
        with self.assertRaises(ValueError):
            validate_effects(arms, values)
        self.assertEqual(intervals([1]*48, [0]*48), dict(delta=48, gained=48, lost=0, low=48, high=48))

    def test_counts(self):
        self.assertEqual(schedule(4), [("continue", "replay"), ("full_ft", "replay"),
                                       ("full_ft", "order"), ("continue", "order")])
        with self.assertRaises(ValueError):
            schedule(3)
        n = 49152
        counts = dict(rows=24*n, codes=12*n, support=n, answer=n, both=n)
        count_checks(dict(unchanged=counts), "replay")
        for change in (dict(rows=n), dict(answer=n-1), dict(both=n-1)):
            with self.assertRaises(ValueError):
                count_checks(dict(unchanged=dict(counts, **change)), "replay")

    def test_original_replay_guard(self):
        from tools.residual.structured_rebinding import PAIR, parents, validate_arm

        n = 49152
        fixed = dict(rows=24*n, codes=12*n, support=n, answer=n, both=n)
        for branch, (before, reference) in parents().items():
            rows = [dict(row, transformed=row["fit"], prep_s=(i+1)/1000, unchanged=fixed)
                    for i, row in enumerate(reference["rows"])]
            run = dict(reference, intervention="replay", reference=PAIR, rows=rows)
            validate_arm(run, branch, "replay", before, reference)
            rows[3]["model"] = "2"*64
            with self.assertRaises(ValueError):
                validate_arm(run, branch, "replay", before, reference)

    def test_render_uses_retained_groups_and_elapsed(self):
        from tools.residual.structured_rebinding_chart import points
        rows = [dict(step=301056, elapsed=119.4, groups=48, groups_change=dict(retained=0)),
                dict(step=307200, elapsed=210.1, groups=47, groups_change=dict(retained=47))]
        self.assertEqual(points(rows, False), [(64, 48), (128, 47)])
        self.assertEqual(points(rows, True), [(119.4, 0), (210.1, 47)])

    def test_paired_layout_results(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.structured_rebinding import audit, parents
        from tools.residual.structured_rebinding_chart import render

        d = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/rebinding"
        path, chart = d/"forks4.json", d/"forks4.svg"
        self.assertEqual(file_sha256(path), "68d4488613fab649b45d6d77213dfeae92163d03c0fb6a7fd71e1d196cd6c363")
        self.assertEqual(file_sha256(chart), "390df0f6cd24539e86d8e540f87442c61c915d3088196a4e07c6cbb8f45135c6")
        data = json.loads(path.read_bytes())
        runs = audit(data, parents())
        for b, current in runs.items():
            self.assertEqual([r["groups"] for r in current["replay"]["rows"]], [0]*8)
            rows = current["order"]["rows"]
            curve = [48]*8 if b == "continue" else [0, 4, 24, 37, 48, 48, 48, 48]
            self.assertEqual([r["groups"] for r in rows], curve)
            self.assertEqual(data["effects"][b]["order-replay"]["end"],
                             dict(delta=48, gained=48, lost=0, low=48, high=48))
            for run in current.values():
                for row in run["rows"]:
                    self.assertEqual(row["controls"]["oracle"]["groups"], 48)
                    self.assertEqual(sum(c["groups"] for c in row["controls"].values()), 48)
                self.assertTrue(all(min(r["transformed"], r["fit"]) >= 730 for r in run["rows"][-2:]))
        self.assertEqual(render(data), chart.read_text())

    def test_recoding_at_fixed_locations(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.structured_rebinding import audit, parents
        from tools.residual.structured_rebinding_chart import render

        base = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/rebinding"
        path = base/"forks6.json"
        self.assertEqual(file_sha256(path), "703ff4f248bb10ab85b1a7fa39761e6c6f03ebab1b43af88bd1ae153ed1386ab")
        data = json.loads(path.read_bytes())
        previous = json.loads((base/"forks4.json").read_bytes())
        self.assertEqual(data["runs"][:4], previous["runs"])
        runs = audit(data, parents())
        for branch, current in runs.items():
            rows = current["binding"]["rows"]
            self.assertEqual([r["groups"] for r in rows], [48 if branch == "continue" else 43]+[48]*7)
            self.assertEqual([r["groups_change"]["lost"] for r in rows], [0]*8)
            for key, expected in (("rows", 9437184), ("codes", 393621), ("answer", 32833), ("support", 393216)):
                self.assertEqual(sum(r["unchanged"][key] for r in rows), expected)
            for row in rows:
                self.assertEqual(row["controls"]["oracle"]["groups"], 48)
                self.assertEqual(sum(c["groups"] for c in row["controls"].values()), 48)
            self.assertTrue(all(min(r["fit"], r["transformed"]) == 768 for r in rows[-2:]))
            for estimate in data["effects"][branch]["binding-replay"].values():
                self.assertEqual(estimate, dict(delta=48, gained=48, lost=0, low=48, high=48))
        self.assertEqual(render(data), (base/"forks6.svg").read_text())

    def test_joint_retention_and_earlier_receipts(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.structured_rebinding import audit, parents
        from tools.residual.structured_rebinding_chart import render

        root = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/rebinding"
        path = root/"forks8.json"
        self.assertEqual(file_sha256(path), "e5f8d5d667d27a6c84ad5d268e995b3636ccbab40b32bcae7b18d4c4499f1838")
        data = json.loads(path.read_bytes())
        self.assertEqual(data["runs"][:6], json.loads((root/"forks6.json").read_bytes())["runs"])
        for branch, arms in audit(data, parents()).items():
            rows = arms["joint"]["rows"]
            self.assertEqual([r["groups"] for r in rows], [48 if branch == "continue" else 47]+[48]*7)
            self.assertEqual(sum(r["groups_change"]["lost"] for r in rows), 0)
            for k, v in dict(rows=393323, codes=393621, support=16282, answer=32833, both=1298).items():
                self.assertEqual(sum(r["unchanged"][k] for r in rows), v)
            for arm, run in arms.items():
                for row in run["rows"]:
                    self.assertEqual(row["controls"]["oracle"]["groups"], 48)
                    self.assertEqual(sum(c["groups"] for c in row["controls"].values()), 48)
                for row in run["rows"][-2:]:
                    self.assertGreaterEqual(min(row["fit"], row["transformed"]), 730)
            for comparator in ("replay", "order", "binding"):
                n = 48 if comparator == "replay" else 0
                contrast = data["effects"][branch]["joint-"+comparator]
                self.assertEqual(contrast["end"], dict(delta=n, gained=n, lost=0, low=n, high=n))
                if comparator == "replay":
                    self.assertTrue(all(x == contrast["end"] for x in contrast.values()))
        self.assertEqual(render(data), (root/"forks8.svg").read_text())
