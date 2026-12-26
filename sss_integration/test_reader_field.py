import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .reader_field import FIELDS, evaluate, paired, read, resolve
from .structured_teaching import Learner


class Field(unittest.TestCase):
    def test_full_size_stop_forward_matches_native(self):
        # Near-tied large logits amplify differences in accumulation order.
        b, h, d = 8, 8, 64
        x = torch.randn(b, 100, 3*h*d, generator=torch.Generator().manual_seed(7611))*6
        q, k, v = x.view(b, 100, 3, h, d).permute(2, 0, 3, 1, 4)
        from .structured_teaching import Block
        layer = Block(h*d, 32, h)
        for packet in (True, False):
            method = layer.packets if packet else layer.sequence
            actual = method(q, k, v, 24)[0][:, :, 98].reshape(b, -1)
            native, value, _ = resolve(x, h, packet, "payload")
            self.assertTrue(torch.equal(native, actual))
            if packet:
                self.assertTrue(torch.equal(native, value))

    def test_constant_attention_and_shift(self):
        x = torch.zeros(2, 100, 3)
        x[:, :, 2] = torch.arange(100)
        x[:, 99, 2] = 1e6
        for i, name in enumerate(FIELDS):
            native, changed, fields = resolve(x, 1, False, name)
            self.assertTrue(torch.allclose(native, torch.full_like(native, 49)))
            expected = (99+4*sum(range(2+i, 98, 4)))/99
            self.assertTrue(torch.allclose(changed, torch.full_like(native, expected)))
            self.assertTrue(torch.allclose(fields, torch.full_like(fields, 1/99)))
        x[:, 98, 0], x[:, 95, 1] = 1, 100
        native, shifted, _ = resolve(x, 1, True, "moved")
        self.assertAlmostEqual(float(native[0]), 97)
        self.assertAlmostEqual(float(shifted[0]), 5)

    def test_real_hooks_and_causal_prefix(self):
        groups = panels(24, 24)["validation"][:2]
        for packet in (False, True):
            net = Learner(packet, 32, 64, 4, 8)
            x = torch.zeros(2, 99, dtype=torch.long)
            with self.assertRaises(ValueError):
                read(net, x, "sham")
            net.eval()
            pin = identity(net)
            r = evaluate(net, groups, 2)
            self.assertEqual(identity(net), pin)
            self.assertFalse(net.layers[3].out._forward_pre_hooks)
            self.assertFalse(net.layers[3].qkv._forward_hooks)
            self.assertEqual(r["records"]["sham"]["score"], r["records"]["free"]["score"])
            if packet:
                self.assertEqual(r["records"]["payload"]["score"], r["records"]["free"]["score"])
                self.assertEqual(r["mass"]["all_rows"][:3], [0.]*3)

    def test_paired_turnover_direction(self):
        x = torch.tensor([True, False, True, True])
        y = torch.tensor([True, True, False, False])
        z = paired(x, y)
        self.assertEqual([z[k] for k in ("retained", "gained", "lost", "delta")], [1, 2, 1, 1])
