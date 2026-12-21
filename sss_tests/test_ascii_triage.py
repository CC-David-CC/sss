import unittest
from pathlib import Path

from sss.suites.ascii_school.triage import ordered, review


class TriageTest(unittest.TestCase):
    def test_order(self):
        data = review(Path(__file__).parents[1])
        self.assertEqual(data["coverage"]["groups"], 19)
        self.assertEqual(set(range(1, 87)), {r["id"] for r in data["rows"]})
        self.assertEqual([r["wave"] for r in data["rows"][:3]], ["Replay"] * 3)
        self.assertEqual(data["coverage"]["cpu_rows"], 18)
        self.assertEqual(
            [s["best_training"]["adam"] for s in data["directions"]], [0.25, 1.0, 0.25]
        )
        self.assertEqual(
            sum(t["blocked"] for t in data["projection"][-1]["trace"]), 54504
        )
        with self.assertRaises(ValueError):
            ordered(data["rows"][:-1])
        with self.assertRaises(ValueError):
            ordered(data["rows"] + [data["rows"][0]])
