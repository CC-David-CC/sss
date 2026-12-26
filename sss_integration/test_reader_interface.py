import unittest

import torch

from sss.suites.ascii_school.reader_transfer import panel, single
from .dnpa_probe import identity
from .reader_interface import evaluate, intervention, inverse, recode
from .structured_teaching import Learner, batch


class Alphabet(unittest.TestCase):
    def setUp(self):
        self.groups = panel("validation", True)

    def test_code_and_inverse(self):
        items = [g["original"] for g in self.groups]
        for examples in (items, list(map(single, items))):
            x, y, support, _ = batch(examples, "cpu")
            for k in range(3):
                encoded = recode(x, k)
                self.assertEqual(set(encoded[:, 5:-1:4].flatten().tolist()), {8, 12, 16})
                self.assertTrue(torch.equal(encoded[:, :5], x[:, :5]))
                self.assertTrue(torch.equal(encoded[:, -1], x[:, -1]))
                emitted = y.clone()
                emitted[:, 0] = encoded.gather(1, (5+4*support)[:, None]).flatten()
                self.assertTrue(torch.equal(inverse(emitted, k), y))
                self.assertFalse((inverse(emitted, k+1)[:, 0] == y[:, 0]).any())
                self.assertFalse((inverse(y, k)[:, 0] == y[:, 0]).any())
                with self.assertRaises(ValueError):
                    recode(encoded, k)

    def test_frozen_rank_and_controls(self):
        for packet in (True, False):
            net = Learner(packet, 32, 64, 4, 4).eval()
            x, _, support, _ = batch([g["original"] for g in self.groups], "cpu")
            with self.assertRaises(ValueError):
                intervention(net, x, support, False)
            net.requires_grad_(False)
            pin = identity(net)
            out = intervention(net, x, support, False)
            self.assertTrue(torch.equal(out["higher"][:, 0]+out["lower"][:, 0], x[:, 5]+x[:, 9]))
            for rotation in (None, 0):
                item = evaluate(net, self.groups[:10], False, "cpu", rotation)
                self.assertEqual(item["oracle"]["strict"], 10)
                self.assertEqual(item["wrong"]["exact"], 0)
                self.assertEqual(item["free"], item["stage1"])
                self.assertEqual("broken" in item, rotation is not None)
            copy = evaluate(net, self.groups[:10], True, "cpu", 1)
            self.assertEqual(set(copy), {"free", "broken"})
            self.assertEqual(pin, identity(net))
