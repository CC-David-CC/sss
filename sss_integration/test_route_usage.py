import unittest
import torch
from sss_integration.ascii_school_cuda import routed, RouteUsage


class RouteTest(unittest.TestCase):
    def test_forward_backward_and_accounting(self):
        torch.manual_seed(99)
        x = torch.randn(5, 4, requires_grad=True)
        ids = torch.tensor([[0, 1], [0, 2], [0, 3], [0, 1], [1, 2]])
        score = torch.randn(5, 2, requires_grad=True)
        up = torch.randn(4, 4, 8, requires_grad=True)
        down = torch.randn(4, 4, 4, requires_grad=True)
        obs = RouteUsage()
        a = routed(x, ids, score, up, down)
        b = routed(x, ids, score, up, down, obs)
        self.assertTrue(torch.equal(a, b))
        inputs = (x, score, up, down)
        for u, v in zip(
            torch.autograd.grad(a.sum(), inputs),
            torch.autograd.grad(b.sum(), inputs),
            strict=True,
        ):
            self.assertTrue(torch.equal(u, v))
        row = obs.report(8)
        self.assertEqual(row["per_expert"], [4, 3, 2, 1])
        self.assertEqual(row["slots"], 64)
        self.assertEqual(row["expert_pad"], 54)
        self.assertEqual(row["sequence_pad"], 2)
        self.assertEqual(row["useful_fraction"], 0.125)
        with self.assertRaises(ValueError):
            obs.report(11)
