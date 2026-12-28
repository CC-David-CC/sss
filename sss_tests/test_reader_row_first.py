"""Test the row-layout BB versus BA diagnostic without accessing any checkpoints."""

from itertools import product
import json
import unittest

from sss.suites.ascii_school.reader_substeps import panels
from tools.residual.reader_ba_first import aligned
from tools.residual.reader_row_first import comparison, intersection
from tools.residual.reader_substeps_row_report import ROOT


class RowFirst(unittest.TestCase):
    def test_intersection_bounds(self):
        for a, b, c in product(range(16), repeat=3):
            bounds = [(v.bit_count(), v.bit_count()) for v in (a, b, c)]
            lo, hi = intersection(4, *bounds)
            self.assertLessEqual(lo, (a & b & c).bit_count())
            self.assertGreaterEqual(hi, (a & b & c).bit_count())
        self.assertEqual(intersection(6, (3, 4), (4, 5), (6, 6)), (1, 4))
        for ranges in ((), ((4, 3),), ((0, 7),), ((False, 2),)):
            with self.assertRaises(ValueError):
                intersection(6, *ranges)

    def test_unchanged_first_read(self):
        self.assertEqual({k: aligned(pairs) for k, pairs in panels().items()},
                         {"practice": 768, "validation": 576, "fresh": 576})

    def test_auxiliary_success_without_native_success(self):
        saved = json.loads((ROOT/"rows-7613-varying-196608.json").read_bytes())
        scores = saved["rows"][-1]["scores"]
        data = list(comparison(scores, "fresh", 576))
        self.assertEqual([r["layer"] for r in data], [2, 4, 6, 8])
        self.assertEqual([r["native_ba"] for r in data], [0]*4)
        self.assertEqual([r["trace_ba"] for r in data], [471, 466, 7, 7])
        self.assertEqual([r["answer_both"] for r in data], [30]*4)
        self.assertEqual([r["bb_ba_both"] for r in data], [0, 0, 24, 30])
        self.assertEqual(data[-1]["aa_ab_both"], 553)
        self.assertEqual(data[1]["familiar_mass"], 1.0)
        self.assertLess(data[1]["ba_mass"], 2e-9)
        row = data[1]
        self.assertEqual((row["native_bb_only_min"], row["native_bb_only_max"]), (576, 576))
        self.assertEqual((row["divergence_min"], row["divergence_max"]), (466, 466))
        self.assertEqual((row["divergence_miss_min"], row["divergence_miss_max"]), (436, 466))
        with self.assertRaises(ValueError):
            list(comparison(scores, "fresh", 768))
