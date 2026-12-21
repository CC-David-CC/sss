import unittest

from sss.suites.ascii_school.shapes import SHAPES, OFFSETS, parameters


class Shapes(unittest.TestCase):
    def test_allocation(self):
        for name in OFFSETS:
            self.assertEqual(sum(SHAPES[name][2]), 16384)
            self.assertEqual(parameters(name), 30482944)
        for name in ("wide-shallow", "deep"):
            self.assertLess(abs(parameters(name) / parameters("flat") - 1), 0.002)

    def test_order(self):
        self.assertEqual(SHAPES["widening"][2][::-1], SHAPES["narrowing"][2])
        self.assertEqual(sorted(SHAPES["wave"][2]), sorted(SHAPES["stepped"][2]))
        self.assertEqual(
            sorted(SHAPES["middle-wide"][2]), sorted(SHAPES["middle-thin"][2])
        )
