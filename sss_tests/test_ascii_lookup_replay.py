import unittest

from sss.suites.ascii_school.lookup_replay import paired_interval, verify_measurement


class Tables(unittest.TestCase):
    def test_impossible_counts(self):
        row = {
            "distinct": 2,
            "changed": 8,
            "first": 1,
            "exact": 0,
            "correct_p": 0.17,
            "shift": 0.01,
        }
        self.assertEqual(verify_measurement(row)["constant"], 0)
        for change in [
            {"distinct": 1},
            {"changed": 4},
            {"first": 3},
            {"exact": 2},
            {"shift": 0.5},
            {"correct_p": float("nan")},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_measurement(row | change)

    def test_table_interval(self):
        self.assertEqual(paired_interval([1.0] * 48), {"mean": 1, "low": 1, "high": 1})
        with self.assertRaises(ValueError):
            paired_interval([1.0] * 47)

    def test_reconcile_effects(self):
        import json
        from copy import deepcopy
        from pathlib import Path

        from sss.suites.ascii_school.lookup_replay import review

        path = Path(__file__).parents[1] / "docs/residual/fixture-v1/same-table.json"
        data = review(json.loads(path.read_bytes()))
        for group, idx, field, bad in [
            ("models", 0, "constant", 49),
            ("paired", 2, "mean", 100),
            ("models", 2, "seed", 4203),
            ("models", 5, "candidate", "0" * 64),
        ]:
            broken = deepcopy(data)
            broken[group][idx][field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                review(broken)
