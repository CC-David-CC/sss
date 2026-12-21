import json
import unittest
from copy import deepcopy
from pathlib import Path

from sss.suites.ascii_school.bit_review import check_bits


class BitReviewTests(unittest.TestCase):
    def test_records(self):
        folder = Path(__file__).parents[1] / "docs/residual/fixture-v1"
        trials = json.loads((folder / "bits.json").read_bytes())
        models = json.loads((folder / "p4.json").read_bytes())
        records = check_bits(trials, models)
        gradient = [r for s in records for r in s["rows"] if r["method"] == "gradient"]
        self.assertEqual(sum(r["measured"] < 0 for r in gradient), 12)
        self.assertEqual(sum(r["validation"] < 0 for r in gradient), 7)
        for key, bad in (
            ("slot", 0),
            ("method", "low"),
            ("validation", float("inf")),
            ("group", -1),
            ("lost", 20),
        ):
            candidate = deepcopy(trials)
            candidate[1]["rows"][1][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_bits(candidate, models)
        with self.assertRaises(ValueError):
            check_bits(trials[::-1], models)
