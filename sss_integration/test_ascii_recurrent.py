import copy
import unittest

import torch

from .ascii_depth_screen import verify_rate
from .ascii_protection import Projection, bounded, codes
from .ascii_recurrent import repeated
from .ascii_school_cuda import Small


def tiny():
    torch.manual_seed(100)
    m = Small(2, 32, 64, 1, 1, 2, 1)
    m.training_dtype = torch.float32
    return m


class RecurrentTests(unittest.TestCase):
    def test_baseline(self):
        m = tiny()
        x = torch.tensor([[1, 2, 3, 4]])
        for fn in (m, lambda x: repeated(m, x, 1, 1)):
            m.zero_grad(set_to_none=True)
            logits = fn(x)
            logits.sum().backward()
            grads = torch.cat([p.grad.flatten() for p in m.parameters()])
            if fn is m:
                expected = (logits.detach(), grads)
            else:
                self.assertTrue(torch.equal(expected[0], logits))
                self.assertTrue(torch.equal(expected[1], grads))

    def test_history_and_causality(self):
        m = tiny()
        x = torch.tensor([[1, 2, 3, 4]])

        def run(k):
            m.zero_grad(set_to_none=True)
            trace = []
            z = repeated(m, x, 4, k, trace)
            self.assertEqual(
                [a["graph"] for a in trace], [False] * (4 - k) + [True] * k
            )
            z.square().sum().backward()
            return z.detach(), m.layers[0].o.weight.grad.clone()

        a, g = run(4)
        b, h = run(1)
        self.assertTrue(torch.equal(a, b))
        self.assertGreater(float((g - h).norm()), 0)
        with torch.no_grad():
            trace = []
            c = repeated(m, torch.tensor([[1, 2, 3, 10]]), 4, 1, trace)
            self.assertTrue(torch.equal(c[:, :3], b[:, :3]))
            self.assertFalse(any(x["graph"] for x in trace))
            self.assertTrue(torch.equal(b, repeated(m, x, 4, 1)))
        for t, k in ((0, 0), (1, 0), (1, 2), (1, True), (1.5, 1)):
            with self.assertRaises(ValueError):
                repeated(m, x, t, k)

    def test_opposing_direction(self):
        for k, expected in ((1, -1), (3, 1)):
            w = torch.tensor(0.5, requires_grad=True)
            state = 0
            for i, u in enumerate([1, 1, -1]):
                with torch.set_grad_enabled(i >= 3 - k):
                    state = state + w * u
            self.assertEqual(torch.autograd.grad(state, w)[0].item(), expected)


class ProtectionTests(unittest.TestCase):
    def test_projection_is_closest_valid_code(self):
        triples = [
            (a, m, x)
            for a in range(1, 16)
            for m in [0, 8, 12, 14, 15]
            for x in range(-3, 19)
        ]
        a, m, x = torch.tensor(triples).T
        y = bounded(a.byte(), m.byte(), x)
        for (a, m, x), v in zip(triples, y.tolist(), strict=True):
            ok = [c for c in range(1, 16) if c & m == a & m]
            self.assertEqual(v, min(ok, key=lambda c: abs(c - x)))
        with self.assertRaises(ValueError):
            bounded(
                torch.tensor([4], dtype=torch.uint8),
                torch.tensor([7], dtype=torch.uint8),
                torch.ones(1),
            )

    def test_restore_rejects_decoder_drift(self):
        q = Projection(tiny(), "prefix")
        p = q.save()
        q.restore(p)
        for key in (
            "mask",
            "anchor",
            "scale",
            "zero",
            "key",
            "version",
            "packet",
            "missing",
            "code",
            "forbidden",
        ):
            with self.subTest(key=key), self.assertRaises((ValueError, KeyError)):
                s = copy.deepcopy(p)
                if key == "packet":
                    s["packet"]["scale"] *= 2
                elif key == "code":
                    s["packet"]["data"][0, 0] ^= 1
                elif key == "forbidden":
                    s["packet"]["data"][0, -1] = 0
                elif key == "missing":
                    del s["mask"]
                elif key in ("anchor", "mask", "scale"):
                    s[key].zero_()
                else:
                    s[key] = None
                q.restore(s)

    def test_boundaries(self):
        q = Projection(tiny(), "prefix")
        before = q.p.detach().clone()
        with torch.no_grad():
            q.p.add_(100.0)
        q.p.grad = torch.ones_like(q.p)
        q.encode()
        q.expand()
        self.assertTrue(torch.equal(q.p[:, :8], before[:, :8]))
        self.assertGreater(q.trace[0]["blocked"], 0)
        self.assertGreater(q.trace[0]["changed"], 0)
        self.assertTrue(torch.all(codes(q.packet["data"]) != 0))


class TransferTests(unittest.TestCase):
    def test_oracle_distance_and_mask_shift(self):
        from unittest.mock import patch

        from sss.suites.ascii_school.retrieval import key_swaps

        from .ascii_school_cuda import materialize
        from .ascii_transfer_screen import chains, check

        for n in (1, 4, 5, 64, 128):
            a, b = chains(n)
            self.assertEqual(a[0].count(b"->"), 2 * n)
            self.assertNotEqual(a[0][a[1].index(1)], b[0][b[1].index(1)])
        pairs = [p for (_, tool, _), p in key_swaps(1) if not tool]
        _, y = materialize(pairs, "cpu")
        logits = torch.zeros(*y.shape, 128)
        for i, (tokens, mask) in enumerate(pairs):
            logits[i, mask.index(1) - 1, tokens[mask.index(1)]] = 1
        with patch(
            "sss_integration.ascii_transfer_screen.repeated", return_value=logits
        ):
            r = check(None, 1, pairs)
        self.assertEqual((r["first"], r["changed"], r["exact"]), (6, 5, 0))


class RateBoundary(unittest.TestCase):
    def test_rate_contract(self):
        verify_rate({}, None)
        for peak in (0.00055, 0.0001375):
            verify_rate({"peak_lr": peak}, peak)
        for spec, rate in [
            ({}, 0.00055),
            ({"peak_lr": 0.00055}, None),
            ({"peak_lr": 0.00055}, 0.0001375),
            ({"peak_lr": 0.04}, 0.04),
        ]:
            with self.assertRaises(ValueError):
                verify_rate(spec, rate)
