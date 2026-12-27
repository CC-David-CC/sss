import unittest
from unittest.mock import patch

from tools.residual.reader_substeps_curricula import boundaries, compare, report, streams
from tools.residual.reader_substeps_trajectories import ROOT, cohort


class Exposure(unittest.TestCase):
    def test_equal_composition_is_not_always_equal_total(self):
        for control, first, last in (("direct", 12288, 24576), ("interleaved", 24576, 49152)):
            self.assertEqual(boundaries(control, 36864, "composition"), (36864, first))
            self.assertEqual(boundaries(control, 49152, "composition"), (49152, last))
            self.assertEqual(boundaries(control, 36864, "total"), (36864, 36864))
            a, b = streams(7612, control, 49152, "composition")
            self.assertEqual(a[0]["C"], b[0]["C"])
            self.assertEqual(a[0] == b[0], control == "interleaved")
            for end in (12288, 24576, 73728):
                with self.assertRaises(ValueError):
                    boundaries(control, end, "composition")

    def test_same_counts_wrong_order(self):
        with patch("tools.residual.reader_substeps_curricula.batches",
                   side_effect=[[("C", (0, 1))], [("C", (1, 0))]]):
            with self.assertRaisesRegex(ValueError, "order"):
                streams(7612, "direct", 36864, "composition")


class MeasuredCounts(unittest.TestCase):
    def test_first_readings(self):
        doc = (ROOT/"DIRECT-FIRST.md").read_text()
        first = report("packet", "direct", 12288)
        second = report("packet", "direct", 36864, "composition")
        for tables, keys in ((first, ("deltas", "paths")),
                             (second, ("deltas", "native", "causal", "budget"))):
            for key in keys:
                self.assertEqual(doc.count(tables[key]), 1)
        for seed, diff in ((7612, 1583), (7613, 1), (7614, -7)):
            self.assertIn(f"|{seed}|fresh|familiar|{diff}|", second["deltas"])
        self.assertIn("|7612|fresh|omitted|-25|1|—|", second["deltas"])

    def test_missing_or_swapped_controls(self):
        ref = cohort("packet", "staged", 12288)
        with self.assertRaisesRegex(ValueError, "cohort"):
            compare(ref, {}, "packet", "direct", 12288, "total")
        with self.assertRaisesRegex(ValueError, "history"):
            compare(ref, ref, "packet", "direct", 12288, "total")
