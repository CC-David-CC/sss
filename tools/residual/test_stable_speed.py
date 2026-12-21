import unittest

from .stable_speed import SKILLS, coverage


class TestCoverage(unittest.TestCase):
    def test_counts(self):
        rows = [
            {
                "seed": 1,
                "end": 64,
                "skill": s,
                "items": 35 if s == "needle" else 32,
                "always": 2,
                "never": 3,
                "variable": 30 if s == "needle" else 27,
                "lost": 1,
                "gained": 0,
            }
            for s in SKILLS
        ]
        t = {"lost": 21, "gained": 0}

        def check(rs):
            return coverage(rs, 1, 64, t)

        self.assertEqual(check(rows), {"always": 42, "never": 63, "variable": 570})
        for bad in [
            rows[:-1],
            rows + rows[:1],
            *[
                rows[:-1] + [dict(rows[-1], **v)]
                for v in [{"always": -1}, {"end": 63}, {"lost": 2}, {"variable": 0}]
            ],
        ]:
            with self.assertRaises(ValueError):
                check(bad)
