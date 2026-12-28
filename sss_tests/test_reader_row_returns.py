"""Tests for serial recovery with no access to item memberships."""

from itertools import product
import unittest

from tools.residual.reader_row_returns import bounds, classify


def row(n, passed, reorder, joint):
    return dict(total=n, passed=passed, exact=passed+reorder, joint=joint,
                wrong_first_miss=0, wrong_second_miss=n-passed-reorder,
                wrong_both_found=0, wrong_reorder_only=reorder)


class SameStarts(unittest.TestCase):
    def test_four_readings(self):
        for missed, a, b, c in product(range(8), repeat=4):
            actual = (missed & a & b & c).bit_count()
            low, high = bounds(3, missed.bit_count(), [x.bit_count() for x in (a, b, c)])
            self.assertLessEqual(low, actual)
            self.assertGreaterEqual(high, actual)

    def test_retention_requires_every_return(self):
        rows = [row(100, 99, 1, 98), row(100, 75, 4, 50), row(100, 97, 2, 98)]
        a = next(classify(rows))
        self.assertEqual((a["lower"], a["upper"]), (21, 25))
        self.assertEqual((a["ranked_lower"], a["ranked_upper"]), (18, 25))
        more = next(classify(rows+[row(100, 5, 2, 6)]))
        self.assertEqual((more["lower"], more["upper"]), (0, 5))

    def test_reordered_view_can_be_the_only_failure(self):
        perfect = row(40, 40, 0, 40)
        x = {r["miss"]: r for r in classify([perfect, row(40, 10, 30, 40), perfect])}
        self.assertEqual(x["all"]["lower"], 30)
        self.assertEqual(x["original"]["upper"], 0)
        self.assertEqual(x["wrong_reorder_only"]["ranked_lower"], 30)

    def test_reject_population_change(self):
        with self.assertRaises(ValueError):
            list(classify([row(40, 32, 0, 30), row(30, 20, 5, 10), row(40, 32, 0, 30)]))
