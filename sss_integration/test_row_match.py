import unittest

import torch

from tools.residual.row_match import credit, match


class Matching(unittest.TestCase):
    def test_pairing(self):
        x = torch.eye(6).repeat(8, 1, 1)
        z = list(match(x, x.flip(2)))
        self.assertEqual(sum(map(credit, z)), 48)
        self.assertEqual(sum(credit(t.roll(1, -1)) for t in z), 0)

    def test_no_shared_signal(self):
        x = torch.eye(48).reshape(8, 6, 48)
        self.assertAlmostEqual(sum(map(credit, match(x, x))), 8)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            list(match(torch.zeros(9, 6, 2), torch.zeros(9, 6, 2)))
