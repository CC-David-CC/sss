import unittest

import torch

from sss.suites.ascii_school.structured_teaching import NUISANCE, panels
from .dnpa_probe import identity
from .reader_exchange import decode, evaluate, outcome, replace
from .structured_teaching import Learner


class Exchange(unittest.TestCase):
    def test_read_only(self):
        for length in (99, 100):
            x = torch.randn(8, length, 32)
            y = replace(x, "swap")
            self.assertTrue(torch.equal(y[:, :98], x[:, :98]))
            self.assertTrue(torch.equal(y[:, 99:], x[:, 99:]))
            self.assertTrue(torch.equal(y[:4, 98], x[4:, 98]))
            self.assertTrue(torch.equal(replace(y, "swap"), x))
            self.assertTrue(torch.equal(replace(x, "sham"), x))
            self.assertFalse(replace(x, "zero")[:, 98].any())
            with self.assertRaises(ValueError):
                replace(x[:3], "swap")

    def test_bidirectional_includes_stop(self):
        truth = torch.tensor([[[2, 7], [1, 7]], [[1, 7], [2, 7]]])
        z = truth.flip(0)
        z[1, 0, 1] = 2
        r, flags = outcome(truth, z, torch.zeros(2, 2, 8), truth)
        self.assertEqual((r["base"], r["retain"], r["inherit_given_correct"]), (2, 0, 1))
        self.assertEqual(flags.tolist(), [0, 1])
        self.assertEqual(r["donor"], [2, 1])

    def test_model_stays_frozen(self):
        groups = panels(24, 24)["validation"][:2]
        for packet in (True, False):
            net = Learner(packet, 32, 64, 4, 8)
            pin = identity(net)
            x = torch.zeros((2, 99), dtype=torch.long)
            with self.assertRaises(ValueError):
                decode(net, x, 4, "sham")
            net.eval()
            with self.assertRaises(ValueError):
                decode(net, x, 4, "bad")
            self.assertFalse(net.layers[3].out._forward_hooks)
            report = evaluate(net, groups, 2)
            self.assertEqual(identity(net), pin)
            for layer in report["layers"].values():
                self.assertEqual(layer["identity"], report["free"])
                for k in NUISANCE:
                    r = layer["edits"][k]
                    self.assertEqual(r["inherit"], r["retain"])
                    self.assertEqual(r["own"], r["donor"])
