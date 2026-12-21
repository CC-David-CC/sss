import unittest

from .dense_lookup import summary


class Panel(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {
                "index": i,
                "tool": t,
                "first": 6 if t else 1,
                "exact": 6 if t else 0,
                "changed": 15 if t else 0,
                "distinct": 6 if t else 1,
                "correct_p": 1.0 if t else 1 / 6,
                "shift": 1.0 if t else 0,
            }
            for i in range(48)
            for t in (False, True)
        ]

    def test_strata(self):
        constant, ideal = summary(self.rows)
        self.assertEqual(
            (constant["constant"], constant["first"], constant["changed"]), (48, 48, 0)
        )
        self.assertEqual(
            (ideal["all_exact"], ideal["exact"], ideal["changed"]), (48, 288, 720)
        )

    def test_reject(self):
        for rows in [
            self.rows[:-1],
            self.rows + [self.rows[0]],
            self.rows[:-1] + [self.rows[1]],
        ]:
            with self.assertRaises(ValueError):
                list(summary(rows))
