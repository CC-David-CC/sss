from unittest import TestCase

import torch

from .start_geometry import directions


class TestStarts(TestCase):
    def test_geometry(self):
        torch.manual_seed(20)
        x = torch.randn(64, 8, dtype=torch.double)
        w = torch.randn(3, 8, dtype=torch.double)
        self.assertTrue(torch.equal(directions(x, w, "random"), w))
        for mode in ("pca", "orthogonal", "sample", "white"):
            v = directions(x, w, mode)
            self.assertTrue(torch.allclose(w.norm(dim=1), v.norm(dim=1)))
            if mode in ("pca", "orthogonal"):
                self.assertTrue(torch.allclose(v @ v.T, torch.diag(w.square().sum(1))))
        u = directions(x, w, "pca")[0]
        z = x - x.mean(0)
        self.assertAlmostEqual(
            float((z @ u).norm() / u.norm()), float(torch.linalg.svdvals(z)[0])
        )
