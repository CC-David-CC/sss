import unittest

import torch

from sss.suites.ascii_school.reader_crossing import ARMS, DONOR, family
from sss.suites.ascii_school.structured_teaching import panels
from .reader_crossing import batch, changed, evaluate, intervene, measure
from .structured_teaching import Learner


class Crossing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = panels(24, 24)["validation"][:2]
        cls.items = list(family(cls.groups[0], 0))
        cls.tokens = batch(cls.items, "cpu")[0]

    def test_independent_record_index(self):
        torch.manual_seed(81)
        for packet in (False, True):
            z = torch.randn(4, 100, 24)
            donor = torch.tensor([3, 2, 1, 0])
            for offset in (False, True):
                before, after = changed(z, 2, packet, donor, offset)
                for j in (98, 99):
                    # Explicit one-head read for each suffix on the first stream.
                    keys = list(range(3, 98, 4)) if packet else list(range(j+1))
                    values = list(range(5, 98, 4)) if packet else keys
                    q = z[0, j, :4]
                    w = (z[0, keys, 8:12] @ q / 2).softmax(0)
                    other = [z[3, 2+(i-2+4*offset) % 96, 16:20] if 2 <= i < 98 else z[0, i, 16:20]
                             for i in values]
                    torch.testing.assert_close(before[0, j-98, :4], w @ z[0, values, 16:20])
                    torch.testing.assert_close(after[0, j-98, :4], w @ torch.stack(other))

    @torch.inference_mode()
    def test_independent_pair_and_hook_lifetime(self):
        torch.manual_seed(21)
        for packet in (False, True):
            net = Learner(packet, 32, 64, 4, 8).eval()
            for arm in ARMS:
                mate = DONOR[arm] or 1
                together = intervene(net, self.tokens[:8], arm)
                alone = intervene(net, self.tokens[[0, mate]], arm, isolated=True)
                for a, b in zip(together, alone):
                    torch.testing.assert_close(a[[0, mate]], b)
                self.assertFalse(any(layer.qkv._forward_hooks or layer.out._forward_pre_hooks
                                     for layer in net.layers))
            with self.assertRaises(ValueError):
                intervene(net, self.tokens[:2], "cross")
            result = evaluate(net, self.groups)
            self.assertEqual(result["controls"]["diagonal"], 0)
            self.assertEqual(result["controls"]["scan"], 2)

    def test_four_inputs_and_score_axes(self):
        truth = batch(self.items, "cpu")[1].view(1, 2, 2, 2, 2, 2)
        target = truth.flip(3)
        logits = torch.zeros(*target.shape[:-1], 32).scatter(-1, target[..., :1], 1.)
        stats, flags = measure(target, logits, truth, truth, "cross")
        self.assertTrue(flags.all())
        self.assertEqual(stats["given_correct"], 16)
        self.assertEqual(stats["diagonal"]+stats["own"], 0)
        for k, n in zip(("key", "relation", "payload", "order"), (4, 4, 8, 8)):
            self.assertEqual(stats["edits"][k], dict(both=n, flips=0 if k == "order" else n))
        target[0, 0, 0, 0, 0, 1] = 1
        self.assertFalse(measure(target, logits, truth, truth, "cross")[1].any())
