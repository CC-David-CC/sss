import math
import unittest

import torch

from sss.suites.ascii_school.attention import (
    annotations,
    lessons,
    probes,
    source,
    verify_splits,
)

from .ascii_heads import aligned, distribution, mute, objective, observe, statistics
from .ascii_recurrent import repeated
from .ascii_school_cuda import Small, materialize


class Heads(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(42)
        self.model = Small(5, 32, 32, 1, 1, 8, 2)
        self.model.training_dtype = self.model.eval_dtype = torch.float32
        self.pairs = probes()[0]
        self.x, self.y = materialize(self.pairs, "cpu")
        self.j = annotations(self.pairs[0])[0]

    def test_labels(self):
        sessions = [lessons(i) for i in (1, 2)]
        verify_splits(sessions, probes(), {})
        with self.assertRaises(ValueError):
            verify_splits([sessions[0], sessions[0]], probes(), {})
        a, b = [], []
        for pair in self.pairs:
            j, (l, r, v) = annotations(pair)
            wrong = annotations(pair, True)[1][-1]
            self.assertEqual(pair[0][v : v + 6], pair[0][j + 1 : -1])
            self.assertNotEqual(v, wrong)
            a.append(v)
            b.append(wrong)
            self.assertIn(pair[0][l : r + 1], pair[0][:40])
        self.assertCountEqual(a, b)
        with self.assertRaises(ValueError):
            source(b"no query")

    def test_gqa_causal_and_observer(self):
        model, x, j = self.model, self.x, self.j
        outputs = []
        h = model.layers[4].o.register_forward_pre_hook(
            lambda m, a: outputs.append(a[0])
        )
        with observe(model) as qkv:
            actual = repeated(model, x, 1, 1)
            logp, selected = aligned(model, qkv[0], self.pairs)
            v = (
                qkv[0][:, : j + 1, -8:]
                .reshape(6, j + 1, 2, 4)
                .transpose(1, 2)
                .repeat_interleave(4, 1)
            )
            mix = (logp.exp().unsqueeze(2) @ v).reshape(6, 32)
            torch.testing.assert_close(mix, outputs[0][:, j], atol=2e-6, rtol=1e-5)
            swapped = x.clone()
            swapped[:, j + 1 :] = 1
            modified = repeated(model, swapped, 1, 1)
            torch.testing.assert_close(
                actual[:, : j + 1], modified[:, : j + 1], atol=0, rtol=0
            )
            self.assertTrue(torch.equal(logp, distribution(model, qkv[1], j)))
            stats = statistics(logp, selected)
            torch.testing.assert_close(stats["js"], stats["js"].transpose(-1, -2))
            self.assertLessEqual(stats["js"].max().item(), math.log(2) + 1e-6)
            torch.testing.assert_close(
                stats["cross_entropy"].diagonal(dim1=-2, dim2=-1), stats["entropy"]
            )
        h.remove()
        with mute(model, 1):
            self.assertFalse(torch.equal(actual, repeated(model, x, 1, 1)))
        self.assertTrue(torch.equal(actual, repeated(model, x, 1, 1)))

    def test_head_credit(self):
        for arm in "BCDEFGI":
            weights = torch.zeros(56, requires_grad=True) if arm == "E" else None
            with observe(self.model) as captured:
                n = 2 if arm in "FI" else 1
                repeated(self.model, self.x, n, n)
                taps = [
                    aligned(self.model, t, self.pairs, arm == "G")[1] for t in captured
                ]
                cost = objective(arm, taps, weights)
                self.model.zero_grad(set_to_none=True)
                cost.mean().backward()
                grad = self.model.layers[4].qkv.weight.grad
                if n == 1:
                    self.assertGreater(grad[:32].norm().item(), 0)
                    self.assertGreater(grad[32:40].norm().item(), 0)
                    self.assertEqual(grad[40:].norm().item(), 0)
                    self.assertIsNone(self.model.layers[4].o.weight.grad)
                if weights is not None:
                    self.assertGreater(weights.grad.norm().item(), 0)
        self.assertIsNone(objective("A", [None]))
        self.assertIsNone(objective("H", [None, None]))
        with self.assertRaises(ValueError):
            objective("F", [torch.ones(6, 8, 3)])


class RowTest(unittest.TestCase):
    def test_rows(self):
        from .ascii_heads import row_loss

        pairs = probes()[0]
        n = annotations(pairs[0])[0] + 1
        z = torch.zeros(6, 8, n)
        for i, p in enumerate(pairs):
            z[i, 2, annotations(p)[1][2]] = 10
        z.requires_grad_()
        real = row_loss(z, pairs, False)
        wrong = row_loss(z, pairs, True)
        self.assertTrue((real < 0.001).all() and (wrong > 10).all())
        real.sum().backward()
        self.assertEqual(int(z.grad.count_nonzero()), 36)
        torch.testing.assert_close(real[2:4], row_loss(z[2:4] + 7, pairs[2:4], False))
        with self.assertRaises(ValueError):
            row_loss(z[:, :, :-1], pairs, False)

    def test_real_layer(self):
        from .ascii_heads import Supervision

        for arm in "JKL":
            model = Small(5, 32, 32, 1, 1, 8, 2)
            pairs = probes()[0]
            x, _ = materialize(pairs, "cpu")
            with observe(model) as logs:
                model(x)
                loss = Supervision(model, arm, logs, None)(list(enumerate(pairs)), 42)
                self.assertFalse(logs)
                loss.backward()
            self.assertTrue(model.layers[4].qkv.weight.grad.norm() > 0)
