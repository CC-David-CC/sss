import unittest

from tools.residual.structured_position import PLACED, contrasts, placement, schedule


class Placement(unittest.TestCase):
    def test_row_and_support_counts(self):
        n = 49152
        base = dict(support=n, answer=n, both=n, codes=12*n, rows=22*n, partner_answer=4096)
        base.update(dict.fromkeys(PLACED, n//24))
        self.assertEqual(placement(base, "distractors")["support"], n)
        placement(dict(base, support=0, both=0), "move")
        placement(dict(base, rows=n*2), "stationary")
        placement(dict(base, rows=n), "fixed")
        for a, change in (("move", {}), ("distractors", {"rows": n*23}),
                          ("stationary", {"support": n-1, "both": n-1}),
                          ("fixed", {"partner_answer": 123}), ("fixed", {"placed_0": 0})):
            with self.assertRaises(ValueError):
                placement(base | change, a)

    def test_schedule_and_cutoffs(self):
        self.assertEqual(schedule(4), [("continue", "move"), ("full_ft", "move"),
                                       ("full_ft", "distractors"), ("continue", "distractors")])
        def readings(v):
            return [dict(groups=[v]*48, elapsed=t) for t in (200, 400)]
        raw = dict(order=readings(1), move=readings(1), distractors=readings(0))
        d = contrasts(raw)
        self.assertEqual(set(d), {"move-distractors"})
        self.assertEqual(d["move-distractors"]["600"]["delta"], 48)
        self.assertIsNone(d["move-distractors"]["300"])
