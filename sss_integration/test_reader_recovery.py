import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .reader_exchange import decode
from .reader_recovery import adapt, batch, identity, prepare, wiring
from .structured_teaching import Learner


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = panels(48, 24)
        cases = [g["original"] for g in data["practice"]]
        cls.bank = [batch(cases[j:j+8], "cpu") for j in range(0, 48, 8)]
        cls.panels = {"old": prepare(data["validation"][:8]), "fresh": prepare(data["validation"][8:16])}

    @torch.inference_mode()
    def test_single_matches_reference_and_sham(self):
        x = self.bank[0][0]
        for packet in (True, False):
            torch.manual_seed(73)
            net = Learner(packet, 32, 64, 4, 8).eval()
            for name, j in (("sham", None), ("four", 4), ("six", 6)):
                reference = decode(net, x, j, "zero" if j else None)
                with wiring(net, name):
                    values = decode(net, x)
                for a, b in zip(values, reference):
                    self.assertTrue(torch.equal(a, b))
            self.assertFalse(any(m.out._forward_hooks for m in net.layers))

    def test_gradient_and_position(self):
        torch.manual_seed(77)
        net = Learner(True, 32, 64, 4, 8)
        for name in ("both", "substitute", "permuted"):
            with wiring(net, name):
                x = torch.randn(2, 99, 32, requires_grad=True)
                prior = net.layers[2].out(x)
                other = net.layers[3].out(x)
                sixth = net.layers[5].out(x)
                expected = torch.nn.functional.linear(x[:, :98], net.layers[3].out.weight)
                torch.testing.assert_close(other[:, :98], expected)
                if name == "both":
                    self.assertEqual(float((other[:, 98]+sixth[:, 98]).abs().max().detach()), 0.)
                else:
                    target = prior[:, 98] if name == "substitute" else prior[:, 98].roll(16, -1)
                    torch.testing.assert_close(other[:, 98], target)
                    grad, = torch.autograd.grad(other[:, 98].sum(), prior)
                    self.assertTrue(torch.equal(grad[:, 98], torch.ones_like(grad[:, 98])))

    def test_temporary_clone_and_exact_replay(self):
        torch.manual_seed(79)
        net = Learner(True, 32, 64, 4, 8).eval()
        initial = identity(net)
        result = adapt(net, self.bank, self.panels, "substitute", (0, 1, 2))
        self.assertEqual(identity(net), initial)
        self.assertEqual(result["split"]["model"], result["rows"][-1]["model"])
        self.assertNotEqual(result["restored"]["model"], initial)
        self.assertFalse(net.training)
