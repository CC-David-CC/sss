"""Check native versus standalone evidence without item-level predictions."""

from itertools import product
import json
import unittest

from tools.residual.reader_row_components import compare, gaps
from tools.residual.reader_substeps_row_report import ROOT


class Components(unittest.TestCase):
    def test_three_start_censuses(self):
        for a, b, correct, ranked, strict in product(range(8), repeat=5):
            if (ranked | strict) & ~correct:
                continue
            native = dict(total=3, exact=correct.bit_count(), joint=ranked.bit_count(),
                          strict=strict.bit_count())
            neither = 7 & ~(a | b)
            value = dict(ba_starts=3, a_at_true_key=a.bit_count(), b_correct=b.bit_count(),
                         ba_both=(a & b).bit_count(), neither=neither.bit_count())
            ranges = gaps(3, native, value)
            for label, mask in (("a_missed", correct & ~a), ("both_missed", correct & neither),
                                ("ranked_both_missed", ranked & neither),
                                ("strict_both_missed", strict & neither)):
                self.assertLessEqual(ranges[label+"_min"], mask.bit_count())
                self.assertGreaterEqual(ranges[label+"_max"], mask.bit_count())

    def test_reject_mismatched_populations(self):
        n = dict(total=12, exact=8, joint=5, strict=2)
        v = dict(ba_starts=12, a_at_true_key=4, b_correct=3, ba_both=1, neither=6)
        self.assertEqual(gaps(12, n, v)["both_missed_min"], 2)
        for bad in (dict(v, neither=7), dict(v, ba_starts=13), dict(v, ba_both=True)):
            with self.assertRaises(ValueError):
                gaps(12, n, bad)
        with self.assertRaises(ValueError):
            gaps(12, dict(n, joint=9), v)

    def test_interim_panel(self):
        run = json.loads((ROOT/"rows-7613-fixed-221184.json").read_bytes())
        scores = run["rows"][-1]["scores"]["fresh"]
        row = compare(scores, "fresh")
        self.assertEqual((row["native"], row["b_value"], row["a_at_true_key"],
                          row["translated_path"], row["direct_path"]), (117, 46, 34, 5, 0))
        self.assertEqual((row["a_missed_min"], row["both_missed_min"]), (83, 42))
        self.assertEqual((row["strict"], row["retained"], row["gained"], row["lost"]), (10, 2, 8, 6))
        scores["reuse"]["26"]["free"]["omitted"]["first"] += 1
        with self.assertRaises(ValueError):
            compare(scores, "fresh")
