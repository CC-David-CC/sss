import unittest

import torch
from torch.nn.attention import SDPBackend, sdpa_kernel

from .ascii_directional import basis, correct
from .test_ascii_recurrent import tiny


class DirectionTests(unittest.TestCase):
    def test_basis(self):
        x = torch.tensor([[0.0, 1.0, 0.0], [0.0, 0.0, 0.0], [0.0, -1.0, 0.0]])
        q, v = basis(x, 1, 77)
        self.assertEqual(v, [1.0])
        self.assertAlmostEqual(abs(float(q["pca"][0, 1])), 1.0)
        with self.assertRaises(ValueError):
            basis(x, 2, 77)

    def test_matches_exact_products(self):
        net = tiny().requires_grad_(False)

        def case(i):
            return torch.tensor([[1, 2, i]]), torch.tensor([[-100, i, 7]])

        with sdpa_kernel(SDPBackend.MATH):
            result = correct(
                net, ([case(i) for i in (10, 11, 12, 13)], case(30)), 42, 2
            )
        self.assertEqual(len(result["records"]), 6)
        for row in result["records"]:
            self.assertGreaterEqual(row["recovered"], -1e-8)
            self.assertLessEqual(row["recovered"], 1)
