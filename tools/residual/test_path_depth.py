import unittest

from .path_depth import panel


class Depth(unittest.TestCase):
    def test_design(self):
        rows = list(panel())
        self.assertEqual(rows, list(panel()))
        self.assertEqual(len(rows), 12)
        for depth in (1, 2, 3):
            self.assertEqual(sum(len(b) for _, d, _, b in rows if d == depth), 32)
