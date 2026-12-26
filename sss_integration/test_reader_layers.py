import unittest
import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_mixed import groups
from .dnpa_probe import identity
from .reader_layers import generate, interval
from .reader_readback import decisions
from .reader_transfer import decode
from .structured_teaching import Learner, batch


class HalfReads(unittest.TestCase):
    @torch.no_grad()
    def test_only_declared_blocks(self):
        data = [g["original"] for g in groups(7511)[:16]]
        x, y, idx, _ = batch(data, "cpu")
        for packet in (False, True):
            net = Learner(packet, 32, 64, 4, 8).requires_grad_(False).eval()
            state = identity(net)
            _, facts, routes, _ = net(x)[-1]
            opts = decisions(routes, facts[:, :, 2])
            opts["oracle"] = F.one_hot(idx, 2).float()
            self.assertTrue(torch.equal(generate(net, x, opts, ("oracle", "oracle")), decode(net, x, opts["oracle"])))
            events = []
            handles = [layer.register_forward_hook(lambda m, a, z: events.append(a[-1])) for layer in net.layers]
            try:
                for a, b in ((None, "hard"), ("hard", None), ("reverse", "hard"), ("hard", "reverse")):
                    events.clear()
                    generate(net, x, opts, (a, b))
                    expected = ([opts.get(a)]*4+[opts.get(b)]*4)*2
                    self.assertEqual(len(events), 16)
                    self.assertTrue(all(e is t for e, t in zip(events, expected, strict=True)))
                with self.assertRaises(KeyError):
                    generate(net, x, opts, ("hard", "unknown"))
            finally:
                for h in handles:
                    h.remove()
            self.assertFalse(any(layer._forward_pre_hooks for layer in net.layers))
            self.assertEqual(identity(net), state)
            self.assertTrue(torch.equal(generate(net, x, opts, (None, None)), decode(net, x)))

    def test_paired_interval(self):
        self.assertEqual(interval([16]*12), dict(pairs=[16]*12, low=192, high=192, delta=192))
        self.assertEqual(interval([-1]*12)["high"], -12)
        with self.assertRaises(ValueError):
            interval([1]*11)
