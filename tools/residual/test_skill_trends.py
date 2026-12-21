import unittest

from .skill_trends import project, unpack


class SkillTrends(unittest.TestCase):
    def test_additive(self):
        dt = [90, 110] * 3
        a = [64, 128, 192, 256, 320, 384]
        self.assertAlmostEqual(project(dt, a), 10)
        self.assertAlmostEqual(project(dt, a[::-1]), -10)
        self.assertEqual(project(dt, [448] * 6), 0)
        with self.assertRaises(ValueError):
            project(dt[:-1] + [float("nan")], a)

    def test_panel(self):
        row = {
            "seed": 4201,
            "round": 2000,
            "skill": "lookup",
            "fresh_correct": 2,
            "correct": 5,
            "practice_correct": 6,
            "fresh_cases": 8,
            "cases": 32,
            "practice_cases": 8,
        }
        for items, reason in [
            ([row], "Incomplete"),
            ([row, row], "Bad skill"),
            ([dict(row, fresh_cases=7)], "Invalid"),
            ([dict(row, correct=33)], "Invalid"),
        ]:
            with self.assertRaisesRegex(ValueError, reason):
                unpack(items, 2304)
