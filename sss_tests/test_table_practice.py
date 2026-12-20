from collections import Counter
import unittest
from sss.suites.ascii_school.table_practice import practice, replace_tables
from sss.suites.ascii_school.chat import text, transcript


class TablePractice(unittest.TestCase):
    def test_control(self):
        a, b = [list(practice(65, k)) for k in ("reuse", "independent")]
        self.assertEqual(len(a), 96)
        counts = Counter()
        for x, y in zip(a, b, strict=True):
            u, v = x["row"], y["row"]
            self.assertEqual(u["tools"], v["tools"])
            self.assertEqual(len(transcript(u)[0]), len(transcript(v)[0]))
            self.assertEqual(u["items"][1], v["items"][1])
            q, t = text(u["items"][0]).split("\n", 1)
            r, s = text(v["items"][0]).split("\n", 1)
            self.assertEqual(q, r)
            self.assertIn("Practice.", q)
            self.assertNotEqual(t, s)
            counts[t] += 1
        self.assertEqual(Counter(counts.values()), {2: 24, 6: 8})

    def test_replacement(self):
        lessons = {str(i): dict(skill_id="ascii.lookup") for i in range(98)}
        ids = list(lessons)
        new, extra = replace_tables(ids, lessons, set(), 65, "reuse")
        self.assertEqual(len(extra), 96)
        self.assertEqual(new[-2:], ids[-2:])
        with self.assertRaises(ValueError):
            replace_tables(ids, lessons, {extra[new[0]]["row"]["id"]}, 65, "reuse")
