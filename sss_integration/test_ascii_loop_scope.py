import copy
import unittest
from types import SimpleNamespace

import torch
from torch.nn import functional as F

from .ascii_depth_screen import bind_depth
from .ascii_recurrent import repeated, segments
from .ascii_school_cuda import Small


def tiny():
    torch.manual_seed(42)
    model = Small(8, 32, 64, 1, 1, 2, 1)
    model.training_dtype = model.eval_dtype = torch.float32
    return model


def explicit(m, tokens, inner, truncate):
    x = m.embed(tokens)
    angle = torch.arange(tokens.shape[1])[:, None] * m.omega

    def apply(v, indices):
        for i in indices:
            v = m.layers[i](v, angle.cos(), angle.sin())
        return v

    seed = apply(x, range(2)) if inner else x
    scope = range(2, 6) if inner else range(8)
    h = apply(seed, scope)
    if truncate:
        h = h.detach()
    h = apply(h + seed, scope)
    return F.linear(m.final(apply(h, (6, 7)) if inner else h), m.embed.weight)


class LoopScope(unittest.TestCase):
    def setUp(self):
        self.net = tiny()
        self.x = torch.tensor([[1, 12, 3, 65, 2, 44]])

    def test_all_gradients_match_independent_unroll(self):
        for scope in ("inner", "full"):
            for k in (1, 2):
                m = copy.deepcopy(self.net)
                ref = copy.deepcopy(self.net)
                seen = []
                for i, block in enumerate(m.layers):
                    block.register_forward_hook(
                        lambda mod, inp, out, i=i: seen.append((i, out.requires_grad))
                    )
                output = repeated(m, self.x, 2, k, scope=scope)
                expected = explicit(ref, self.x, scope == "inner", k == 1)
                self.assertTrue(torch.equal(output, expected))
                output[..., 3].sum().backward()
                expected[..., 3].sum().backward()
                for p, q in zip(m.parameters(), ref.parameters(), strict=True):
                    self.assertGreater(p.grad.norm().item(), 0)
                    torch.testing.assert_close(p.grad, q.grad)
                left, core, right = segments(m, scope)
                self.assertEqual(len(left + core + right), 8)
                self.assertEqual(len({id(b) for b in left + core + right}), 8)
                ids = list(range(8))
                order = ids if scope == "full" else ids[2:6]
                repeat = [(i, k == 2) for i in order] + [(i, True) for i in order]
                outer = [(i, True) for i in ids]
                self.assertEqual(
                    seen, repeat if scope == "full" else outer[:2] + repeat + outer[-2:]
                )

    def test_base_identity_and_causality(self):
        m = self.net
        for scope in ("full", "inner"):
            self.assertTrue(
                torch.equal(repeated(m, self.x, 1, 1, scope=scope), m(self.x))
            )
            m.eval()
            with torch.no_grad():
                trace = []
                out = repeated(m, self.x, 3, 1, trace, scope=scope)
                self.assertTrue(
                    torch.equal(out, repeated(m, self.x, 3, 3, scope=scope))
                )
                self.assertFalse(any(p["graph"] for p in trace))
                y = self.x.clone()
                y[:, -1] += 1
                z = repeated(m, y, 3, 1, scope=scope)
                torch.testing.assert_close(z[:, :-1], out[:, :-1])
            m.train()

    def test_reject_unknown_or_wrong_depth(self):
        for scope in ("both", "", None):
            with self.assertRaises(ValueError):
                repeated(self.net, self.x, 2, 2, scope=scope)
        with self.assertRaises(ValueError):
            segments(SimpleNamespace(layers=[None] * 6), "inner")

    def test_independent_run_identity(self):
        # The model contract includes the scope, so a different loop cannot resume it.
        class Dummy:
            layers = range(8)

            def parameters(self):
                yield SimpleNamespace(numel=lambda: 30482944)

        host = SimpleNamespace(net=Dummy(), spec={})
        args = SimpleNamespace(
            profile="small",
            balanced=True,
            screen=True,
            depth_screen={"forward": 2, "backward": 1},
        )
        full = bind_depth(host, args, "test")
        self.assertEqual(host.net.forward.keywords["scope"], "full")
        args.depth_screen["scope"] = "inner"
        self.assertNotEqual(full, bind_depth(host, args, "test"))
        self.assertEqual(host.net.forward.keywords["scope"], "inner")
