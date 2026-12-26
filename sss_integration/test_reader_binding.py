import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .reader_binding import alignment, cross, evaluate, read, rearrange
from .reader_exchange import decode
from .structured_teaching import Learner, batch


class Binding(unittest.TestCase):
    def test_alignment_and_offset(self):
        x = torch.arange(99)[None].repeat(2, 1)
        x[1, 2:98] = x[0, 2:98].view(24, 4).roll(5, 0).flatten()
        index = alignment(x)
        self.assertTrue(torch.equal(index[0], (torch.arange(24)+5) % 24))
        for packet in (True, False):
            v = x[:, None, :, None].float()
            if packet:
                v = v[:, :, 5:98:4]
            aligned = rearrange(v, packet, "aligned", index)
            self.assertTrue(torch.equal(aligned, v))
            shifted = rearrange(v, packet, "offset", index)
            if packet:
                self.assertTrue(torch.equal(shifted, v.roll(-1, 2)))
            else:
                self.assertTrue(torch.equal(shifted[:, :, 2:94], v[:, :, 6:98]))
                self.assertTrue(torch.equal(shifted[:, :, :2], v[:, :, :2]))
        x[1, 2] = 200
        with self.assertRaises(ValueError):
            alignment(x)

    def test_known_carrier(self):
        for packet in (True, False):
            for length in (99, 100):
                x = torch.zeros(2, length, 3)
                x[:, 98, 0] = 1.
                x[0, 3, 1] = x[1, 7, 1] = 100.
                v = (5, 9) if packet else (3, 7)
                x[:, v, 2] = torch.tensor([[1., 2.], [3., 4.]])
                for mode, expected in (("sham", [1., 4.]), ("weights", [2., 3.]),
                                       ("values", [3., 2.]), ("both", [4., 1.])):
                    native, changed, l1, _ = cross(x, 1, packet, mode)
                    self.assertEqual(native.flatten().tolist(), [1., 4.])
                    self.assertEqual(changed.flatten().tolist(), expected)
                    self.assertEqual(l1.tolist(), [2., 2.])

    def test_read_equivalence_and_hooks(self):
        groups = panels(24, 24)["validation"][:2]
        x = batch([groups[0][k] for k in ("original", "key")], "cpu")[0]
        for packet in (True, False):
            model = Learner(packet, 32, 64, 4, 8).eval()
            pin = identity(model)
            with torch.inference_mode():
                y, z = decode(model, x, 4, "swap")
                a, b, *_ = read(model, x, "both")
                self.assertTrue(torch.equal(a, y))
                self.assertTrue(torch.allclose(b, z, atol=1e-5, rtol=1e-5))
                with self.assertRaises(ValueError):
                    read(model, x, "bad")
            report = evaluate(model, groups, size=2)
            self.assertEqual(report["controls"]["oracle"]["groups"], 2)
            self.assertEqual(report["controls"]["blind"]["groups"], 0)
            self.assertFalse(model.layers[3].qkv._forward_hooks)
            self.assertFalse(model.layers[3].out._forward_pre_hooks)
            self.assertEqual(identity(model), pin)
