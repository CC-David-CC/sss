import unittest

from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import memory
from sss.suites.ascii_school.needle_practice import reposition


class AllRows(unittest.TestCase):
    def test_all(self):
        rows = list(memory(512, 1, "practice-position-fixture"))
        for i in range(14):
            a, b = [reposition(row, i) for row in rows[:2]]
            self.assertEqual(a["pair"], b["pair"])
            self.assertNotEqual(a["id"], b["id"])
            for old, row in zip(rows[:2], [a, b], strict=True):
                p, answer = map(text, row["items"])
                self.assertEqual(answer, text(old["items"][1]))
                self.assertEqual(
                    p.splitlines()[i + 1], p.split("Key ")[-1][:-1] + "=" + answer
                )
        self.assertEqual(reposition(rows[-1], 2), rows[-1])
        with self.assertRaises(ValueError):
            reposition(rows[0], -1)
