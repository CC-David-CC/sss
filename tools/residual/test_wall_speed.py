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

    def test_interrupted(self):
        from .wall_speed import resumed

        prefix = [{"round": i} for i in range(289, 297)]
        lines = [
            "START jump 304 Mon Dec 21 08:24:20 AM UTC 2026",
            *[f'METRIC {{"round":{i}}}' for i in range(297, 305)],
            "DONE jump 304 Mon Dec 21 08:26:20 AM UTC 2026",
        ]
        duration, rows = resumed(lines, prefix)["jump", 304]
        self.assertIsNone(duration)
        self.assertEqual(len(rows), 16)
        for bad in (prefix[:-1], prefix + prefix):
            with self.assertRaises(ValueError):
                resumed(lines, bad)
