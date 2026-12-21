import unittest

import torch

from .skill_projection import basis, joint, pairwise


class Projection(unittest.TestCase):
    def test_joint(self):
        g = torch.tensor([[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0]], dtype=torch.float64)
        x = torch.tensor([3.0, -2.0], dtype=g.dtype)
        self.assertEqual(joint(g, x).tolist(), [0.0, -2.0])
        self.assertEqual(pairwise(g[:2]).tolist(), [0.0, 0.0])
        self.assertEqual(joint(g[:2], x * 0).tolist(), [0.0, 0.0])

    def test_rank(self):
        g = torch.eye(4, dtype=torch.float64)
        self.assertEqual(basis(g, 2).shape, (2, 4))
        with self.assertRaisesRegex(ValueError, "Rank"):
            basis(g * 0, 2)
