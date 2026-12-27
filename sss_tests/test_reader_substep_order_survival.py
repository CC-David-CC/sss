import unittest
from itertools import product

from tools.residual.reader_substeps import turnover
from tools.residual.reader_substeps_order_survival import audit, check, compare, encode, summarize


def cells(masks):
    readings = []
    for i, mask in enumerate(masks):
        c = dict(membership=dict(n=len(mask), strict=sum(mask)))
        if i:
            c["change"] = turnover(masks[i-1], mask)
        readings.append(c)
    return readings


class SameGroups(unittest.TestCase):
    def test_all_four_reading_patterns(self):
        masks = list(zip(*product(range(2), repeat=4)))
        self.assertEqual(encode(masks), list(range(16)))
        self.assertEqual(check([1]*16, cells(masks)), dict(
            start=8, both=2, first_only=2, returned=2, neither=2,
            new_at_start=1, all_four=1, later_pair=2, earlier_return=1, first_at_third=1))

    def test_equal_adjacent_totals_hide_a_difference_in_persistence(self):
        a = [[0, 0], [1, 0], [1, 1], [1, 0]]
        b = [*a[:3], [0, 1]]
        self.assertEqual(cells(a), cells(b))
        for observations, expected in ((a, 1), (b, 0)):
            codes = encode(observations)
            counts = [codes.count(i) for i in range(16)]
            self.assertEqual(check(counts, cells(a))["both"], expected)

    def test_same_total_different_tables(self):
        base = [[1]*12+[0]*12]*4
        rotation = [[0]*12+[1]*12]*4
        result = compare(base, rotation, 12)
        self.assertEqual(result["pair"]["both"], 0)
        row = audit(result, cells(base), cells(rotation), 2, 12)
        self.assertEqual((row["change"], row["points"]), (0, 0))
        self.assertAlmostEqual(row["sd"], 12*2**0.5)
        result["pair"]["lost"] = 0
        with self.assertRaises(ValueError):
            audit(result, cells(base), cells(rotation), 2, 12)

    def test_reject_missing_and_inconsistent_census(self):
        for bad in ([[1]]*3, [[1]]*3+[[True]], [[1]]*3+[[0, 1]]):
            with self.assertRaises(ValueError):
                encode(bad)
        with self.assertRaises(ValueError):
            summarize([0]*15+[True], 1)
        history = cells([[1]]*4)
        history[2]["change"] = dict(retained=0, gained=1, lost=1)
        with self.assertRaises(ValueError):
            check([0]*15+[1], history)
