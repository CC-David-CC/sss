import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .reader_refresh import POLICIES, batch, choose, evaluate, family, intervene, refresh, writes
from .structured_teaching import Learner


class Refresh(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = panels(24, 24)["validation"][:1]
        cls.tokens, _, cls.loc, _ = batch(list(family(cls.groups[0], 0))[:8], "cpu")

    @torch.inference_mode()
    def test_isolated_projection_all_depths(self):
        torch.manual_seed(76)
        net = Learner(True, 32, 64, 4, 8).eval()
        x = self.tokens
        values = []
        hooks = [layer.qkv.register_forward_hook(lambda _, args, out:
                 values.append(out.view(8, 99, 3, 4, -1)[:, 5:98:4, 2])) for layer in net.layers]
        net(x)
        for h in hooks:
            h.remove()
        rows = x[:, 2:98].reshape(-1, 4)
        got = writes(net, x[:, :2].repeat_interleave(24, 0), rows, torch.arange(24).repeat(8))
        torch.testing.assert_close(got.view(8, 8, 24, 4, 8), torch.stack(values), atol=1e-6, rtol=1e-5)
        with self.assertRaises(ValueError):
            writes(net, x[:, :2], rows[:8], torch.tensor([24]*8))

    @torch.inference_mode()
    def test_full_stale_and_pair_reversal(self):
        torch.manual_seed(79)
        net = Learner(True, 32, 64, 4, 8).eval()
        x, loc, guess = self.tokens, self.loc, self.loc.roll(1)
        rows = x[:, 2:98].reshape(8, 24, 4)
        donor = torch.arange(8) ^ 3
        stale = intervene(net, x, "cross")
        for p in POLICIES:
            pick, data = choose(rows, rows[donor], loc, loc[donor], guess, p)
            if p in ("third", "placebo"):
                self.assertFalse(((pick[:, -1] == loc) | (pick[:, -1] == loc[donor])).any())
            if p in ("pair", "placebo"):
                self.assertEqual(data.shape, (8, 2, 4))
            base = refresh(net, x, loc, guess, p)
            reverse = refresh(net, x[donor], loc[donor], guess[donor], p)
            for a, b in zip(base, reverse):
                torch.testing.assert_close(a[donor], b)
            if p == "header":
                for a, b in zip(base, stale):
                    torch.testing.assert_close(a, b)
        self.assertFalse(any(layer.qkv._forward_hooks or layer.out._forward_pre_hooks for layer in net.layers))
        report = evaluate(net, self.groups)
        self.assertEqual(report["scores"]["header"]["answers"], report["scores"]["cross"]["answers"])
