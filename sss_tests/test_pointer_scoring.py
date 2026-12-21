import unittest
from sss.suites.ascii_school.pointer_scoring import signed, audit


class Scoring(unittest.TestCase):
    def test_cost(self):
        self.assertEqual([signed(i, 6) for i in (0, 2, 3, 4, 6)], [-6, -2, 0, 2, 6])
        for v in (-1, 7, True, 2.5):
            with self.assertRaises(ValueError):
                signed(v, 6)

    def test_swaps(self):
        table = [
            dict(
                table="abc",
                key=k,
                target=t,
                initial="a",
                exact=t == "a",
                passes=1,
                path="a",
                oracle=t,
            )
            for k, t in enumerate("aaabbb")
        ]
        out = audit(table, True)
        self.assertEqual(
            [
                out[k]
                for k in (
                    "constant",
                    "net_points",
                    "different_target_changed",
                    "both_correct",
                    "path_and_answer",
                )
            ],
            [1, 0, 0, 0, 3],
        )
        for r in table:
            r.update(initial="b" if r["target"] == "a" else "a", exact=False)
        out = audit(table, False)
        self.assertEqual(
            [
                out[k]
                for k in (
                    "none_correct",
                    "net_points",
                    "different_target_changed",
                    "both_correct",
                )
            ],
            [1, -6, 9, 0],
        )
        for r in table:
            r.update(initial=r["target"], exact=True)
        out = audit(table, False)
        self.assertEqual(
            [
                out[k]
                for k in (
                    "all_correct",
                    "net_points",
                    "different_target_changed",
                    "both_correct",
                )
            ],
            [1, 6, 9, 9],
        )
        table[-1]["key"] = 0
        with self.assertRaises(ValueError):
            audit(table, False)
