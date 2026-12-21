import unittest
from collections import Counter

from sss.suites.ascii_school.call_practice import lessons, panel
from sss.suites.ascii_school.chat import text


class TestPractice(unittest.TestCase):
    def test_matched(self):
        plans = lessons(4201, 64, set())
        control = plans["correlated"]
        for name, examples in plans.items():
            items = list(panel(4201, 64, name))
            counts = Counter((len(text(r["items"][0])), r["skill"]) for r in items)
            self.assertEqual(sum(v for (n, k), v in counts.items() if n == 52), 128)
            self.assertEqual(
                counts[52, "tool_pair"],
                {"balanced": 64, "correlated": 128, "reversed": 0}[name],
            )
            self.assertEqual(
                [r["items"][1:] for r in items],
                [r["items"][1:] for r in panel(4201, 64, "correlated")],
            )
            for i in range(0, len(control), 4):
                self.assertEqual(
                    sum(len(e["tokens"]) for e in examples[i : i + 4]),
                    sum(len(e["tokens"]) for e in control[i : i + 4]),
                )
                self.assertEqual(
                    [sum(e["mask"]) for e in examples[i : i + 4]],
                    [sum(e["mask"]) for e in control[i : i + 4]],
                )

    def test_reject(self):
        with self.assertRaises(ValueError):
            lessons(4201, 4, {next(panel(4201, 4, "balanced"))["id"]})
