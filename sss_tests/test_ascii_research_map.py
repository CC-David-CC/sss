import unittest
from pathlib import Path

from sss.suites.ascii_school.research_map import parse


class ResearchMapTests(unittest.TestCase):
    registry = (Path(__file__).parents[1] / "docs/residual/RESEARCH.md").read_text()

    def test_spine(self):
        rows = parse(self.registry)
        self.assertEqual(
            [rows[i - 1]["category"] for i in (3, 37, 61, 70, 86)],
            [
                "Numerical representation",
                "Optimizer architecture",
                "Immutable bit-level weight protection",
                "Hybrid programmed and learned intelligence",
                "Reusable protected neural circuits",
            ],
        )
        self.assertEqual(len({r["origin"] for r in rows}), 9)
        self.assertEqual(rows[-1]["id"], 115)
        self.assertEqual(len(rows), 115)

    def test_stages_and_links(self):
        rows = parse(self.registry)
        self.assertEqual(len({r["family"] for r in rows}), 9)
        self.assertEqual(rows[88]["stage"], "B")
        self.assertIn("digit-sum-v1", rows[88]["studies"])
        self.assertIn("lora-composition-v1", rows[88]["studies"])
        self.assertEqual(rows[114]["stage"], "I")
        self.assertTrue(
            all(r["experiment"] and r["explorer"] and r["acceptance"] for r in rows)
        )

    def test_corrupt_register(self):
        for old, new in (
            ("| 1 |", "| 2 |"),
            ("| 70 |", "| 71 |"),
            ("2,37", "2,116"),
            ("2,37", "1,2"),
            ("| Planned |", "| Certified |"),
            ("| Matter |", "| Other |"),
            ("Learning dynamics", ""),
        ):
            with self.subTest(old=old), self.assertRaises(ValueError):
                parse(self.registry.replace(old, new, 1))
