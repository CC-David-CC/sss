import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .reader_exchange import batch, decode
from .reader_windows import boundaries, evaluate, hybrid, transitions
from .structured_teaching import Learner


class Windows(unittest.TestCase):
    def test_subset_turns_and_lost_success(self):
        self.assertEqual(boundaries(15), (0,))
        self.assertEqual(boundaries(6), (2, 6))
        self.assertEqual(boundaries(5), (0, 2, 4, 6))
        for mask in (-1, 16, True):
            with self.assertRaises(ValueError):
                boundaries(mask)
        flags = {k: torch.tensor([int(k & 1), int(bool(k & 2) and not k & 4)]) for k in range(16)}
        edges, scores = transitions(flags)
        self.assertEqual(len(edges), 32)
        for a, b in zip(scores, (1., .5, -.5, 0.)):
            self.assertAlmostEqual(a, b)

    @torch.inference_mode()
    def test_prefix_reconstruction(self):
        torch.manual_seed(40)
        groups = panels(24, 24)["validation"][:2]
        tokens = batch([g[k] for k in ("original", "needed") for g in groups], "cpu")[0]
        for packet in (True, False):
            net = Learner(packet, 32, 64, 4, 8).eval()
            own, logits = decode(net, tokens)
            pred, raw = hybrid(net, tokens, 15)
            self.assertTrue(torch.equal(pred, own.roll(2, 0)))
            torch.testing.assert_close(raw, logits.roll(2, 0))
            prefix = []
            handles = [layer.register_forward_pre_hook(
                lambda _, args: prefix.append(args[0][:, :98].clone())) for layer in net.layers]
            net(tokens)
            for h in handles:
                h.remove()
            for mask in (1, 6, 9, 14):
                # Independent reference loads a clean prefix on every block.
                first = hybrid(net, tokens, mask)
                def restore(j):
                    def use(_, args):
                        x = prefix[j]
                        if mask & (1 << (j//2)):
                            x = x.roll(2, 0)
                        return (torch.cat((x, args[0][:, 98:]), 1), *args[1:])
                    return use
                handles = [layer.register_forward_pre_hook(restore(j)) for j, layer in enumerate(net.layers)]
                other = decode(net, tokens)
                for h in handles:
                    h.remove()
                for a, b in zip(first, other):
                    torch.testing.assert_close(a, b)
            data = evaluate(net, groups, 4)
            self.assertEqual(data["readings"][-1]["joint"], data["free"]["groups"])
            self.assertFalse(any(layer._forward_pre_hooks for layer in net.layers))
