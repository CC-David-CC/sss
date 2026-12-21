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
