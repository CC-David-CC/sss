import unittest

from sss.suites.ascii_school import SKILLS
from tools.residual.practice_exposure import summarize


class PracticeExposureTests(unittest.TestCase):
    def setUp(self):
        skills = sorted(SKILLS)
        self.lessons = {str(i): skills[i % len(skills)] for i in range(2049)}
        self.first = [str(i) for i in range(2048)]
        self.second = [str(i) for i in range(1, 2049)]

    def test_counts_reuse_and_unseen(self):
        result = list(summarize(self.lessons, [self.first, self.second]))
        self.assertEqual(sum(r["presentations"] for r in result), 4096)
        self.assertEqual(sum(r["unique"] for r in result), 2049)
        self.assertEqual(sum(r["never"] for r in result), 0)
        self.assertTrue(all(r["max_reuse"] == 2 for r in result))

    def test_rejects_unknown_and_duplicate_lessons(self):
        for bad in ([*self.first[:-1], "unknown"], [*self.first[:-1], self.first[0]]):
            with self.assertRaises(ValueError):
                list(summarize(self.lessons, [bad]))

    def test_missing_window_or_skill_is_rejected(self):
        with self.assertRaises(ValueError):
            list(summarize(self.lessons, []))
        with self.assertRaises(ValueError):
            list(summarize({"x": next(iter(SKILLS))}, [self.first]))


if __name__ == "__main__":
    unittest.main()
