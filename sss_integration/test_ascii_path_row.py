import unittest

import torch

from sss.suites.ascii_school.path_practice import lesson_set
from tools.residual.path_depth import panel

from .ascii_path_row import measure, positions
from .ascii_recurrent import new_model


class Rows(unittest.TestCase):
    def test_source(self):
        for ex, dest in lesson_set("rename", 9):
            ids = ex["tokens"] + ex["targets"][-1:]
            mask = b"\0" + ex["mask"]
            q, i, cols = positions((ids, mask))
            self.assertEqual(ids[cols[i] : cols[i] + 2], dest.encode())
            self.assertNotEqual(
                ids[cols[(i + 1) % 4] : cols[(i + 1) % 4] + 2], dest.encode()
            )
            self.assertEqual(positions((ids[: q + 1], mask)), (q, i, cols))

    def test_gradient(self):
        net = new_model(11)
        pairs = [g[3][0] for g in list(panel())[:3]]
        size = max(len(p[0]) for p in pairs)
        layer = net.layers[4]
        x = torch.randn(3, size, layer.d + 2 * layer.g * layer.h, requires_grad=True)
        a = measure(net, x, pairs)
        b = measure(net, x, pairs, True)
        torch.testing.assert_close(a.roll(-1, 1), b)
        (-a[:, 0].sum()).backward()
        for k, pair in enumerate(pairs):
            j = positions(pair)[0]
            self.assertEqual(float(x.grad[k, j + 1 :].abs().sum()), 0)
            self.assertGreater(float(x.grad[k, j].abs().sum()), 0)

    def test_relative(self):
        from .ascii_path_row import relative_loss

        x = torch.zeros(3, 4, 2, dtype=torch.double, requires_grad=True)
        loss = relative_loss(x)
        self.assertAlmostEqual(
            loss.item(), 6 * torch.log(torch.tensor(4.0, dtype=torch.double)).item()
        )
        loss.backward()
        self.assertTrue((x.grad[:, 0] < 0).all())
        self.assertTrue((x.grad[:, 1:] > 0).all())
        y = torch.randn_like(x)
        torch.testing.assert_close(relative_loss(y), relative_loss(y - 1000))
        self.assertLess(
            relative_loss(y + torch.tensor([1.0, 0.0, 0.0, 0.0])[None, :, None]),
            relative_loss(y),
        )
