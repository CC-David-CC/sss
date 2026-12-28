"""Check the overlap bounds against individually observed two-program outcomes."""

from itertools import product
import unittest

from tools.residual.reader_route_overlap import diagnosis, overlap, selective


class RouteOverlap(unittest.TestCase):
    def test_all_three_start_intersections(self):
        for size in range(4):
            for a, b, c in product(range(1 << size), repeat=3):
                low, high = overlap(size, a.bit_count(), b.bit_count(), c.bit_count())
                self.assertLessEqual(low, (a & b & c).bit_count())
                self.assertGreaterEqual(high, (a & b & c).bit_count())

    def test_all_two_start_controls_and_costs(self):
        for target, baseline, negative, edited, joint, ab0, ab1 in product(range(4), repeat=7):
            gains = [(target & ~x).bit_count() for x in (baseline, negative)]
            kept, lost = ab0 & ab1, ab0 & ~ab1
            bounds = selective(2, target.bit_count(), gains, (edited & target).bit_count(),
                               (joint & target).bit_count(), kept.bit_count(), lost.bit_count())
            hit = target & ~baseline & ~negative
            for name, event in (("only", hit), ("reordered", hit & edited), ("ranked", hit & joint),
                                ("ab_kept", hit & kept), ("ab_lost", hit & lost)):
                self.assertLessEqual(bounds[name+"_min"], event.bit_count())
                self.assertGreaterEqual(bounds[name+"_max"], event.bit_count())

    def test_subsets_and_disjoint_controls(self):
        out = selective(576, 10, (9, 8), 9, 7, 570, 2)
        self.assertEqual((out["only_min"], out["only_max"]), (7, 8))
        self.assertEqual((out["reordered_min"], out["ranked_min"]), (6, 4))
        self.assertEqual((out["ab_kept_min"], out["ab_lost_max"]), (1, 2))
        self.assertEqual(selective(10, 10, (5, 5), 10, 10, 0, 0)["only_min"], 0)

    def test_bad_sizes(self):
        for inputs in ((0, 0, (0, 0), 0, 0, 0, 0), (4, 1, (1, 2), 1, 0, 1, 1),
                       (4, 2, (1, 2), 1, 0, 2, 3), (4, 2, (1, 1), 1, True, 2, 2)):
            with self.assertRaises(ValueError):
                selective(*inputs)

    def test_only_count_operation_errors_when_key_supplied(self):
        for target, base, negative, errors in (("repeat_free", "self_free", "shift_free", None),
                                               ("self_correct", "self_free", "self_swapped", 3)):
            score = dict(exact=5, second=7, joint=6, exact_joint=4, edits={"order": {"both": 4}})
            changes = {key+"_to_"+target: dict(BA=dict(exact=dict(gained=k, lost=1)),
                                                AB=dict(exact=dict(kept=9, lost=1)))
                       for key, k in ((base, 4), (negative, 5))}
            result = diagnosis(dict(calls=80, cells={target: {"BA": score}}, changes=changes),
                               dict(target=target, baseline=base, negative=negative))
            self.assertEqual(result["wrong_operation"], errors)
            self.assertEqual(result["both_ranked_without_answer"], 2)
            self.assertEqual((result["only_min"], result["only_max"]), (4, 4))
