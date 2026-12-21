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
                {
                    "balanced": 64,
                    "correlated": 128,
                    "reversed": 0,
                    "explicit": 64,
                    "noun": 64,
                }[name],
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

    def test_explicit(self):
        import json

        from sss.suites.ascii_school.school import verify

        for seed in (4201, 4202, 4203):
            plans = lessons(seed, 48, set())
            for a, b in zip(plans["explicit"], plans["balanced"], strict=True):
                self.assertEqual(a["mask"], b["mask"])
                self.assertEqual(
                    bytes(t for t, m in zip(a["targets"], a["mask"]) if m),
                    bytes(t for t, m in zip(b["targets"], b["mask"]) if m),
                )
            x = next(i for i in panel(seed, 48, "explicit") if i["skill"] == "tool_box")
            prompt = text(x["items"][0])
            self.assertIn(" not ", prompt)
            x["items"][1]["arguments"] = json.dumps({"label": prompt.split()[4][:2]})
            with self.assertRaises(AssertionError):
                verify(x)

    def test_noun(self):
        for seed in (4201, 4202, 4203):
            plans = lessons(seed, 48, set())
            for a, b in zip(plans["explicit"], plans["noun"], strict=True):
                self.assertEqual(a["mask"], b["mask"])
                self.assertEqual(
                    [x for x, m in zip(a["targets"], a["mask"]) if m],
                    [x for x, m in zip(b["targets"], b["mask"]) if m],
                )
            rows = list(panel(seed, 48, "noun"))
            for i in range(0, len(rows), 16):
                cells = Counter()
                for r in rows[i : i + 16]:
                    q = text(r["items"][0])
                    cells[q.split()[1], q.split()[3], len(q)] += 1
                self.assertEqual(len(cells), 8)
                self.assertEqual(set(cells.values()), {2})
