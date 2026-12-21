import unittest

from .perturb_state import recovery


class Settling(unittest.TestCase):
    def test_rebound(self):
        self.assertEqual(recovery([1, 0.01, 0.1] + [0] * 6), 3)
        self.assertIsNone(recovery([1] * 9))
        with self.assertRaises(ValueError):
            recovery([1] * 8 + [float("nan")])
