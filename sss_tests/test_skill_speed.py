import unittest

from tools.residual.skill_speed import SEEDS, SKILLS, contributions


class SkillSpeed(unittest.TestCase):
    def setUp(self):
        self.w = [
            {
                "seed": s,
                "end": 704,
                "skill": k,
                "fresh_prior": 64,
                "fresh_current": 128,
                "fresh_denominator": 512,
            }
            for s in SEEDS
            for k in SKILLS
        ]
        self.t = [
            {
                "seed": s,
                "end": 704,
                "width": 64,
                "runner_seconds": 21,
                "previous_fresh": 21,
                "fresh": 42,
                "fresh_gain_per_runner_second": 1,
            }
            for s in SEEDS
        ]

    def test_sum(self):
        self.assertAlmostEqual(
            sum(r["answers_per_second"] for r in contributions(self.w, self.t, 704)), 3
        )

    def test_bad(self):
        for w, t in [
            (self.w[:-1], self.t),
            (self.w, self.t[:-1]),
            (self.w * 2, self.t),
            (self.w, [self.t[0] | {"fresh": 43}]),
        ]:
            with self.assertRaises(ValueError):
                list(contributions(w, t, 704))
