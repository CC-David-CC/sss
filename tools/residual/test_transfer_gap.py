import unittest
from xml.etree import ElementTree

from .transfer_gap import SEEDS, SKILLS, chart, compare


class Gap(unittest.TestCase):
    def test_rank(self):
        rows = [
            {
                "skill": k,
                "seed": s,
                "start": 1,
                "end": 384,
                "fresh_attempts": 3072,
                "familiar_attempts": 3072,
                "fresh_hits": 0 if k == "lookup" else 3072,
                "familiar_hits": 3072,
                "fresh_per_1000s": 0,
            }
            for k in SKILLS
            for s in SEEDS
        ]
        result = compare(rows)
        self.assertEqual(result[0]["missed"], 9216)
        svg = "".join(chart(result, 384))
        ElementTree.fromstring(svg)
        self.assertIn("100.0%", svg)
        for bad in (
            rows[:-1],
            rows + rows[:1],
            [dict(rows[0], end=385, start=2)] + rows[1:],
        ):
            with self.assertRaises(ValueError):
                compare(bad)
