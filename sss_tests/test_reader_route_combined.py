from collections import defaultdict
from copy import deepcopy
from itertools import combinations_with_replacement, product
import unittest

from tools.residual.reader_route_combined import combined, compare


def census(n):
    """Every possible multiset of n starts and four binary responses per start."""
    out = defaultdict(set)
    for starts in combinations_with_replacement(product((0, 1), repeat=4), n):
        cells = [(x, a, b, y, x*a, x*b, y*a, y*b) for x, a, b, y in starts]
        evidence = tuple(map(sum, zip(*cells)))
        out[evidence].add(starts.count((0, 0, 0, 1)))
    return out


def sample(base, first, key, both, bad_first, bad_key, mode="repeat"):
    records = {}
    names = ("self_free", mode+"_free", "self_correct", mode+"_correct",
             "shift_correct" if mode == "repeat" else "wrong_correct", mode+"_swapped")
    for name, passed in zip(names, (base, first, key, both, bad_first, bad_key), strict=True):
        records[name] = set(passed)
    totals, moves = {}, {}
    for name, group in records.items():
        totals[name] = {"BA": {"strict": len(group)}}
    for i, j in ((0, 1), (0, 2), (1, 3), (2, 3), (4, 3), (5, 3)):
        a, b = records[names[i]], records[names[j]]
        change = dict(kept=len(a & b), lost=len(a-b), gained=len(b-a))
        moves[names[i]+"_to_"+names[j]] = {"BA": {"strict": change}}
    return dict(cells=totals, changes=moves)


class Combination(unittest.TestCase):
    def test_endpoints_attained(self):
        # 15,504 distinct five-start multisets before grouping by their recorded margins.
        for key, observed in census(5).items():
            self.assertEqual(combined(5, *key), (min(observed), max(observed)))

    def test_reject_incompatible_cycle(self):
        # Each of the four pairs is feasible in isolation. The first three
        # force equality and contradict the fourth pair.
        with self.assertRaisesRegex(ValueError, "same starts"):
            combined(2, 1, 1, 1, 1, 1, 1, 1, 0)

    def test_no_unmeasured_overlap_assumed(self):
        self.assertEqual(combined(4, 0, 2, 2, 4, 0, 0, 2, 2), (0, 2))
        self.assertEqual(combined(4, 4, 0, 0, 4, 0, 0, 0, 0), (0, 0))
        self.assertEqual(combined(0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0))

    def test_exclude_both_wrong_controls(self):
        for first in ("repeat", "row"):
            fixture = sample([], [], [], [1, 2, 3, 4, 5], [1, 2, 6], [2], first)
            row = compare(fixture, first, "BA", "strict")
            self.assertEqual((row["together_only_min"], row["together_only_max"]), (5, 5))
            self.assertEqual((row["excluded_min"], row["excluded_max"]), (2, 3))

    def test_pair_drift(self):
        source = sample([1], [2], [1, 3], [1, 2, 4], [3], [])
        for change in source["changes"]:
            for key in ("lost", "gained", "kept"):
                bad = deepcopy(source)
                bad["changes"][change]["BA"]["strict"][key] += 1
                with self.assertRaisesRegex(ValueError, "Unmatched"):
                    compare(bad, "repeat", "BA", "strict")
        with self.assertRaisesRegex(ValueError, "Unknown"):
            compare(source, "repeat", "BA", "order")

    def test_no_nested_sets_required(self):
        source = sample([1, 6], [1, 2, 6], [3, 4, 6], [1, 2, 3, 5], [0, 9], [2, 6])
        row = compare(source, "repeat", "BA", "strict")
        self.assertLessEqual(row["excluded_min"], 1)
        self.assertGreaterEqual(row["excluded_max"], 1)
