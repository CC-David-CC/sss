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
