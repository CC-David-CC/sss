import unittest

import torch

from sss.suites.ascii_school.attention import lessons
from sss_integration.ascii_contrast import centered, contrast
from sss_integration.ascii_school_cuda import batches


class ContrastTest(unittest.TestCase):
    def test_training(self):
        torch.set_num_threads(1)
        p = [
            (e["lesson_id"], (e["tokens"] + e["targets"][-1:], b"\0" + e["mask"]))
            for e in lessons(1)[:24]
        ]
        (batch,) = batches(p, 4096)
        pairs = [v for _, v in batch]
        z = torch.zeros((24, 150, 128))
        for i, (d, m) in enumerate(pairs):
            j = m.index(1)
            z[i, j - 1, d[j]] = 5
        self.assertLess(centered(z, pairs, False).mean(), 0.1)
        self.assertGreater(centered(z, pairs, True).mean(), 4)
        self.assertTrue(
            torch.allclose(
                centered(z, pairs, False), centered(z + torch.arange(128), pairs, False)
            )
        )
        with self.assertRaises(ValueError):
            centered(z[:-1], pairs[:-1], False)
        with self.assertRaises(ValueError):
            centered(z, pairs[::-1][:1] + pairs[1:], False)
        net = torch.nn.Identity()
        with contrast(net) as factory:
            signal = factory("M")
            net(z.requires_grad_())
            signal(batch, 168).backward()
            self.assertGreater(z.grad.abs().sum(), 0)
            self.assertEqual(len(signal.totals), 1)
        self.assertFalse(net._forward_hooks)
