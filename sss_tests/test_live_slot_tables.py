"""Public arithmetic on synthetic evidence. No reader or training data needed."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.residual.learned.slot_live_report import PANELS, SEEDS, assemble, extract, sources
from tools.residual.learned.slot_live_tables import tables
from .test_live_slot_report import sample


class LiveTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        refs = sources()
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            cls.report = assemble([extract(sample(root, refs, s, p)[0], refs)
                                   for s in SEEDS for p in PANELS], refs)

    def test_totals_and_order(self):
        gains, answers, changes, costs = tables(self.report)
        self.assertIn("| 7612 | validation | 0 | 550 | 550 | 572 | 569 | 1650 | 1081 | 1710 |", gains)
        self.assertEqual(len(answers.splitlines()), 14)
        self.assertEqual(changes.count("550/0/0"), 24)
        self.assertEqual(costs.count("115200 | 2.00 | 1.00 | 8.00 | 8.00 | 18.00"), 6)

    def test_unmatched(self):
        for key, value in (("calls", 0), ("census_calls", 0), ("evaluation_s", 9.)):
            report = deepcopy(self.report)
            report["grid"]["7614/fresh"][key] = value
            with self.assertRaises(ValueError):
                tables(report)

    def test_impossible_retention_or_reference(self):
        report = deepcopy(self.report)
        item = report["grid"]["7613/validation"]
        item["retention"]["unchanged"]["BA"]["strict"]["lost"] = 1
        with self.assertRaises(ValueError):
            tables(report)
        report = deepcopy(self.report)
        report["grid"]["7613/validation"]["comparison"]["BA"]["action_only"] = 1
        with self.assertRaises(ValueError):
            tables(report)
