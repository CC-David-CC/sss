import unittest

from sss.suites.ascii_school import SKILLS
from tools.residual.tool_drops import SEEDS, drops, first


class TestDrops(unittest.TestCase):
    def test_transition(self):
        rows = [
            {
                "seed": s,
                "skill": k,
                "round": i,
                "correct": a,
                "cases": 32,
                "fresh_cases": 8,
                "fresh_correct": int(a != 0),
            }
            for s in SEEDS
            for k in SKILLS
            for i, a in enumerate([24, 0, 24], 1)
        ]
        self.assertEqual(len(list(drops(rows, 3))), 63)
        rows[0]["correct"] = 23
        self.assertEqual(len(list(drops(rows, 3))), 62)
        with self.assertRaises(ValueError):
            list(drops(rows[:-1], 3))

    def test_span(self):
        p = (bytes([1, 5, 6, 8, 7, 5, 65, 8]), bytes([0, 0, 1, 1, 0, 0, 1, 1]))
        pred = [5, 6, 8, 7, 5, 65, 8]
        self.assertEqual(first(p, pred), "exact")
        pred[5] = 66
        self.assertEqual(first(p, pred), "2/1/65/66")
        pred[1] = 8
        self.assertEqual(first(p, pred), "1/1/CALL/END_TURN")
