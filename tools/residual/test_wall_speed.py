import unittest

from .wall_speed import elapsed, intervals


class Timing(unittest.TestCase):
    def test_interval(self):
        start = "START pilot 258 Mon Dec 21 06:13:40 AM UTC 2026"
        metric = 'METRIC {"round":258}'
        end = "DONE pilot 258 Mon Dec 21 06:14:18 AM UTC 2026"
        lines = [start, metric, end]
        self.assertEqual(intervals(lines)["pilot", 258][0], 38)
        self.assertEqual(intervals(lines[:2]), {})
        for bad in [
            lines * 2,
            [end],
            [metric],
            [start, end],
            [start, metric, end.replace("pilot", "other")],
        ]:
            with self.assertRaises(ValueError):
                intervals(bad)
        with self.assertRaises(ValueError):
            elapsed(intervals(lines), "pilot", [258], [])
