"""Check what can be learned from aggregate standalone and chained responses."""

from itertools import product
import json
import unittest

from tools.residual.reader_row_calls import calls, compare, requests, span
from tools.residual.reader_substeps_lag_groups import ROOT
from sss.suites.ascii_school.reader_substeps import panels


class RowCalls(unittest.TestCase):
    def test_every_two_request_response_mask(self):
        # Each bit represents a starting key. Key and order masks are
        # already restricted to correct originals, as in a score file.
        for aa, ab, bb, ba in product(range(4), repeat=4):
            exact = aa | ab << 2 | bb << 4
            ab_hits = (aa & ab).bit_count()
            cross = (bb & ba).bit_count()
            for key, order in product(range(exact+1), repeat=2):
                if (key | order) & ~exact:
                    continue
                result = span(2, exact.bit_count(), ab_hits, cross, ba.bit_count(),
                              key.bit_count(), order.bit_count())
                actual = (bb & ~ba & (key >> 4) & (order >> 4)).bit_count()
                self.assertLessEqual(result["contrast_min"], actual)
                self.assertGreaterEqual(result["contrast_max"], actual)
                self.assertLessEqual(result["bb_min"], bb.bit_count())
                self.assertGreaterEqual(result["bb_max"], bb.bit_count())

    def test_partial_intersection_and_missing_edits(self):
        # 10 AA and 10 AB hits force 7 BB. Two pass BA too.
        r = span(10, 27, 10, 2, 5, 26, 25)
        self.assertEqual((r["bb_min"], r["bb_max"]), (7, 7))
        self.assertEqual((r["contrast_min"], r["contrast_max"]), (2, 5))

    def test_impossible_counts(self):
        for args in [(10, 27, 10, 0, 4, 26, 25), (10, 20, 5, 4, 3, 19, 19),
                     (10, 22, 5, 0, 0, 23, 1), (10, 5, 4, 1, 1, 4, 4),
                     (10, 17, 6, 1, 1, True, 3)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                span(*args)

    def test_alignment_and_old_prompts(self):
        self.assertEqual(requests(panels()["fresh"][:1]), 12)
        data = json.loads((ROOT/"fields-7612-packet-staged.json").read_bytes())
        scores = data["rows"][-1]["scores"]["fresh"]
        row = calls(scores, 576)
        self.assertEqual((row["value"], row["key"]), (572, 567))
        scores["reuse"]["26"]["free"]["familiar"]["first"] -= 1
        with self.assertRaises(ValueError):
            calls(scores, 576)

    def test_different_routes_to_the_same_contrast(self):
        for seed, lower, first in [(7612, 493, 576), (7613, 470, 0), (7614, 0, 575)]:
            def fresh(name):
                return json.loads((ROOT/name).read_bytes())["rows"][-1]["scores"]["fresh"]
            old = calls(fresh(f"fields-{seed}-packet-staged.json"), 576)
            now = fresh(f"rows-{seed}-varying-196608.json")
            result = compare(old, now, 576)
            self.assertEqual((result["joint_min"], result["ba_first"]), (lower, first))
            self.assertEqual(result["ranked_min"], max(0, lower+first-576))
            now["native"]["cells"]["omitted"]["controls"]["solver"]["strict"] -= 1
            with self.assertRaises(ValueError):
                compare(old, now, 576)
