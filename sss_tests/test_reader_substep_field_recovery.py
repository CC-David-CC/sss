import unittest

from tools.residual.reader_substeps_field_recovery import histogram, reconcile
from tools.residual.reader_compose import turnover


def example(paths):
    rows = list(zip(*(map(int, path) for path in paths), strict=True))
    cells = [dict(membership=dict(n=len(row), strict=sum(row))) for row in rows]
    for i in range(1, len(rows)):
        cells[i]["change"] = turnover(rows[i-1], rows[i])
    return histogram(rows, len(paths)), cells


class Recovery(unittest.TestCase):
    def test_different_returns_same_adjacent_counts(self):
        a, cells = example(("1011", "0000"))
        b, other = example(("1000", "0011"))
        self.assertEqual(cells, other)
        self.assertEqual(reconcile(a, cells, 2), (1, 1, 0, 0, 0, 0))
        self.assertEqual(reconcile(b, cells, 2), (1, 0, 0, 0, 1, 0))

    def test_every_pattern_and_bad_pairs(self):
        a, cells = example([f"{i:04b}" for i in range(16)])
        self.assertEqual(a, [1]*16)
        self.assertEqual(reconcile(a, cells, 16), (4, 1, 1, 1, 1, 1))
        cells[-1]["change"]["lost"] += 1
        with self.assertRaisesRegex(ValueError, "overlap"):
            reconcile(a, cells, 16)
        for bad in ([True]+a[1:], a[:-1], [0]+a[1:]):
            with self.assertRaisesRegex(ValueError, "histogram"):
                reconcile(bad, cells, 16)
        for bad in ([[0]]*3, [[0]]*3+[[True]], [[0]]*3+[[]]):
            with self.assertRaises(ValueError):
                histogram(bad, 1)
