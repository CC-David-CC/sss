import unittest

import torch

from .ascii_bit_screen import select


class BitChecks(unittest.TestCase):
    def test_legal_matched_intervention(self):
        u = torch.full((2, 32), 7, dtype=torch.uint8)
        mask = torch.zeros_like(u)
        mask[:, 0:8] = 15
        u[:, 8] = 8
        scale = torch.tensor([[0.01], [0.125]])
        g = torch.ones((2, 32))
        g[:, :9] = 500
        g[1, 20] = -4
        edits = select(u, mask, scale, g, 3, torch.Generator().manual_seed(1))
        self.assertEqual(edits[0][:4], ("gradient", 1, 20, -4))
        self.assertTrue(
            all(r == 1 and c > 8 and count == 22 for _, r, c, p, count in edits)
        )
        self.assertNotEqual(edits[1][2], 20)
        for bit in (-1, 4, 0.5, True):
            with self.assertRaises(ValueError):
                select(u, mask, scale, g, bit, None)
        with self.assertRaises(ValueError):
            select(u, mask | 15, scale, g, 2, None)
