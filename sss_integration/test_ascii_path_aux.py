import unittest

import torch

from .ascii_path_aux import WEIGHT, Address


class AddressTest(unittest.TestCase):
    def test_gradient(self):
        torch.manual_seed(17)
        net = torch.nn.Module()
        net.embed = torch.nn.Embedding(128, 16)
        x = torch.randn(2, 5, 16, requires_grad=True)
        batch = [
            ("b", (b"", bytes([0, 0, 1, 1, 1]))),
            ("a", (b"", bytes([0, 0, 0, 1, 1]))),
        ]
        aux = Address(net, {"a": "Z9", "b": "A0"})
        aux.capture(None, None, x)
        loss = aux(batch, 5)
        loss.backward()
        self.assertTrue(torch.isfinite(loss))
        self.assertEqual((x.grad.norm(dim=-1) > 0).nonzero().tolist(), [[0, 1], [1, 2]])
        self.assertIsNone(net.embed.weight.grad)
        self.assertAlmostEqual(
            float(loss.detach()), float(aux.losses[0]) * WEIGHT / 5, places=5
        )
        pieces = []
        for i in range(2):
            aux.capture(None, None, x[i : i + 1])
            pieces.append(aux(batch[i : i + 1], 5))
        torch.testing.assert_close(sum(pieces), loss)
