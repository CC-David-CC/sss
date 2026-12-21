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

    def test_query(self):
        from sss.suites.ascii_school.needle_practice import query_pair

        rows = list(memory(512, 2, "practice-query-fixture"))
        for keep in (0, 1):
            a, b = query_pair(*rows[:2], keep, set())
            x, y = [text(r["items"][0]) for r in (a, b)]
            self.assertEqual(x.rsplit("\n", 1)[0], y.rsplit("\n", 1)[0])
            self.assertEqual(sum(i != j for i, j in zip(x, y, strict=True)), 1)
            self.assertEqual(
                [text(r["items"][1]) for r in (a, b)],
                [text(r["items"][1]) for r in rows[:2]],
            )
            with self.assertRaises(ValueError):
                query_pair(*rows[:2], keep, {(a, b)[1 - keep]["id"]})
        with self.assertRaises(ValueError):
            query_pair(rows[0], rows[2], 0, set())

    def test_variants(self):
        from sss.records import digest
        from sss.suites.ascii_school.interventions import boundary, contract
        from sss.suites.ascii_school.needle_practice import variants

        lessons = {}
        for row in memory(512, 2, "train-fixture"):
            v = {"skill_id": "ascii.needle", "row": row}
            lessons[digest(v)] = v
        a, b, excluded = variants(lessons, set(), "needle-control")
        self.assertFalse(a or b)
        mapped, extra, also = variants(lessons, set(), "needle-query")
        self.assertEqual(also, excluded)
        self.assertEqual(len(extra), 6)
        self.assertEqual(set(mapped.values()), set(extra))
        self.assertEqual(
            (mapped, extra, also),
            variants(dict(reversed(list(lessons.items()))), set(), "needle-query"),
        )
        self.assertEqual(boundary("needle-query"), 768)
        self.assertNotEqual(
            contract("p", "needle-control"), contract("p", "needle-query")
        )
        with self.assertRaises(ValueError):
            variants(lessons, excluded, "needle-query")
