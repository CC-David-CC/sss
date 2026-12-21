import unittest

from tools.residual.dense_elapsed import adapt, intervals


class Clock(unittest.TestCase):
    lines = (
        "VERIFIED 4201 512",
        '{"event":"fresh","at":"2026-12-21T07:26:48Z","spec":{"seed":4201}}',
        'METRIC {"round":576}',
        "DONE 4201 576 Mon Dec 21 07:30:05 AM UTC 2026",
    )

    def test_clock(self):
        self.assertEqual(intervals(adapt(self.lines))["4201", 576][0], 197)

    def test_bad(self):
        for case in (
            self.lines[:-1],
            self.lines[1:],
            self.lines * 2,
            ["VERIFIED 4202 512", *self.lines[1:]],
        ):
            with self.assertRaises(ValueError):
                intervals(adapt(case))
