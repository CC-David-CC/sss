from copy import deepcopy
import json
import unittest

from sss.records import file_sha256
from tools.residual.reader_averaging import ROOT, report


class CapacityReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "averaging-capacity.json"
        cls.rows = json.loads(cls.path.read_text())

    def test_receipt(self):
        self.assertEqual(file_sha256(self.path), "b43c33bde53da6b1d5b117be02d629514cfb6444d477e7b6f76dcb8e4ee52bf5")
        self.assertEqual((ROOT / "AVERAGING-CAPACITY.md").read_text().count(report(self.rows)), 1)

    def test_partial_duplicates_and_mismatches(self):
        for rows in (self.rows[1:], self.rows[1:]+[self.rows[1]]):
            with self.assertRaises(ValueError):
                report(rows)
        for key, bad in (("initial", "00"*32), ("draws", "00"*32), ("steps", 99),
                         ("allocated_bytes", 10**10), ("gpu", "another card"), ("steady_s", 0.)):
            rows = deepcopy(self.rows)
            rows[0][key] = bad
            with self.assertRaises(ValueError):
                report(rows)
