import unittest

from sss.suites.ascii_school.reader_budget import allocations, candidates, cases, check_stream, panels, select, topology


class Budget(unittest.TestCase):
    def test_slots_and_ties(self):
        blocks = list(allocations(1536))
        self.assertEqual(sorted(i for block in blocks for i in block), list(range(1536)))
        tied = select([1]*1536)
        relation = select([(i//8) % 2 for i in range(1536)])
        for block in blocks:
            self.assertEqual(sum(tied[i] for i in block), 1)
            self.assertEqual(tied[block[0]], 1)
            self.assertEqual(len({i % 8 for i in block}), 1)
            self.assertEqual({i//8 % 4 for i in block}, set(range(4)))
            self.assertEqual(sum(relation[i] for i in block if i//8 % 2), 1)
        with self.assertRaises(ValueError):
            select([0]*31)
        with self.assertRaises(ValueError):
            check_stream({}, b"")
        with self.assertRaises(ValueError):
            panels(b"")

    def test_independent_and_aligned(self):
        seen = set()
        for name, groups in candidates(set()).items():
            items = cases(groups, name)
            self.assertEqual(len(items), 16*len(groups))
            for group in groups:
                keys = {topology(x.rows) for x in group.values()}
                self.assertTrue(seen.isdisjoint(keys))
                seen.update(keys)
            for i, e in enumerate(items):
                stale = items[i ^ 3]
                self.assertEqual(e.query[1] != stale.query[1], bool(i//8 % 2))
                self.assertEqual(stale.rows[e.support()][3], items[i ^ 2].value)
                self.assertNotEqual(e.support(), stale.support())

    def test_credit_requires_realized_selective_benefit(self):
        from tools.residual.reader_budget import POLICIES, compare

        def effect(x, y):
            return dict(delta=x-y, low=x-y, high=x-y, retained=min(x, y),
                        gained=max(x-y, 0), lost=max(y-x, 0))

        scores = {k: dict(answers=n, groups=g) for k, n, g in (
            ("free", 1536, 96), ("same", 1536, 96), ("dual", 1536, 96), ("single", 1200, 0))}
        for name in POLICIES:
            gain = {"joint": 300, "best": 336, "worst": 0}.get(name, 150)
            chosen = gain if name != "wrong" else 300
            scores[name] = dict(answers=1200+gain, change=effect(1200+gain, 1200),
                                by_gain=[0, 384-chosen, chosen],
                                relation={"relation": 384, "key": 0}.get(name, 192))
        contrasts = {k: effect(1500, row["answers"]) for k, row in scores.items() if k not in ("joint", "free")}

        def assess(controls=True):
            return compare(scores, contrasts, [0, 1200, 336], controls)

        self.assertTrue(assess()["passed"])
        self.assertFalse(assess(False)["passed"])
        contrasts["swapped"]["low"] = 0
        self.assertFalse(assess()["passed"])
        scores["swapped"]["relation"] += 1
        with self.assertRaises(ValueError):
            assess()

    def test_wrong_payoff_or_calibration(self):
        from tools.residual.reader_budget import FITS, check_fit

        model = {k: dict(predicted=.25, observed=.25, error=.25) for k in FITS}
        check_fit(8, model, [1, 4, 3], 4, 6)
        with self.assertRaises(ValueError):
            check_fit(8, model, [1, 4, 3], 4, 5)
        model["joint"]["predicted"] = -.5
        with self.assertRaises(ValueError):
            check_fit(8, model, [1, 4, 3], 4, 6)

    def test_frozen_allocation_results(self):
        import json
        from sss.records import file_sha256
        from tools.residual.reader_budget import check, references
        from tools.residual.reader_exchange import ROOT

        path = ROOT/"budget1.json"
        self.assertEqual(file_sha256(path), "3fe7b4cea6a8f6bc0763e451b48dd1941ad910e9fcec7fa402c060fd477244c2")
        refs = [r for r in references() if r["cell"].startswith("packet")]
        runs = json.loads(path.read_bytes())
        self.assertEqual(len(runs), 4)
        for row, ref in zip(runs, refs, strict=True):
            result = check(row, ref)
            self.assertFalse(result["passed"])
            self.assertEqual(row["max_deviation"], 0.)
            self.assertEqual(result["eligible"], row["cell"] == "packet_route" or row["mode"] == "repeat")
            if row["mode"] == "repeat":
                self.assertEqual(result["headroom"], 83)
                for policy, exact, strict, flips in (("joint", 1284, 11, 68), ("request", 1271, 48, 18),
                                                     ("swapped", 1265, 9, 79), ("best", 1354, 49, 24)):
                    s = row["scores"][policy]
                    self.assertEqual((s["answers"], s["groups"], s["edits"]["order"]["flips"]),
                                     (exact, strict, flips))
                self.assertEqual(row["contrasts"]["request"]["low"], -9)
                self.assertEqual(row["contrasts"]["swapped"]["low"], -12)
            if row["cell"] == "packet_route":
                self.assertEqual(result["headroom"], 1)
