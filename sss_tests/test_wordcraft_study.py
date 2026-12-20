import unittest
from sss.suites.wordcraft import SKILLS, panel, assess, grade, next_level


class WordCraft(unittest.TestCase):
    def test_panels(self):
        seen = set()
        for level in range(1, 5):
            rows = panel("test", dict.fromkeys(SKILLS, level), 128)
            for row in rows:
                self.assertNotIn(row["id"], seen)
                seen.add(row["id"])
                expected = row["expected"]
                self.assertTrue(grade(row, expected))
                self.assertFalse(grade(row, dict(expected, namespace="other")))
                self.assertFalse(
                    grade(
                        row,
                        dict(expected, arguments=dict(expected["arguments"], doc=-1)),
                    )
                )
        self.assertEqual(len(seen), 5120)

    def test_adaptive(self):
        levels = dict.fromkeys(SKILLS, 2)
        replies = {
            r["id"]: r["expected"] if r["skill"] == "read" else None
            for r in panel("fixture", levels)
        }
        scores = assess("fixture", levels, replies)
        self.assertEqual(scores["read"]["next_level"], 3)
        self.assertEqual(scores["write"]["next_level"], 1)
        self.assertEqual(next_level(2, 25, 32), 2)
        replies.popitem()
        with self.assertRaises(ValueError):
            assess("fixture", levels, replies)
