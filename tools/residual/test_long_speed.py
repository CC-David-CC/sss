import unittest

from .long_speed import trends


class TestSpeed(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {
                "seed": s,
                "round": i,
                "exact": 0,
                "fresh": i // 64,
                "seconds": i,
                "gained": 0,
                "lost": 0,
                "retained": 0,
            }
            for s in (4201, 4202, 4203)
            for i in range(1, 641)
        ]
        self.timers = [
            {
                "seed": s,
                "end": i,
                "width": 64,
                "runner_seconds": 100,
                "fresh": i // 64 - 63 / 64,
            }
            for s in (4201, 4202, 4203)
            for i in (576, 640)
        ]

    def test_known(self):
        stats = list(trends(self.rows, self.timers[::-1], 2))
        self.assertEqual(len(stats), 3)
        self.assertEqual(stats[0]["fresh_per_1000s"], 10)
        self.assertEqual(stats[0]["frozen_per_1000s"], 0)

    def test_invalid(self):
        for t in [
            self.timers[1:],
            self.timers * 2,
            [dict(r, runner_seconds=float("nan")) for r in self.timers],
        ]:
            with self.assertRaises(ValueError):
                list(trends(self.rows, t, 2))
