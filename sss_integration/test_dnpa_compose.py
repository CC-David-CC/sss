from collections import Counter
from random import Random
import unittest

import torch

from sss.suites.ascii_school.dnpa_compose import ARMS, payloads, requests, resolve
from sss.suites.ascii_school.dnpa_pairs import table
from .dnpa_compose import Run, encode, evaluate, expectation, read
from .dnpa_field_train import losses
from .dnpa_probe import identity
from .dnpa_student import Student


class ComposeTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(88)
        self.net = Student().eval().requires_grad_(False)
        self.rows = []
        for i in range(8):
            t = table("practice", i)
            digits = payloads(Random(i), sorted({s for s, _, _ in t.facts}))
            self.rows.append(dict(facts=t.facts, start=t.start, path=t.paths[0],
                                  values=[digits[d] for _, _, d in t.facts],
                                  tags=[i % 2]*len(t.facts), tag=i % 2, pair=digits[t.answer(t.paths[0])]))
        self.data = encode(self.rows, False, "cpu")

    def test_support_and_payload(self):
        codes = payloads(Random(123), range(8))
        self.assertEqual(len({resolve(v, q, 0) for v in codes.values() for q in range(8)}), 64)
        a, b = [Counter(requests(i, flag) for i in range(192)) for flag in (False, True)]
        self.assertFalse(a.keys() & b.keys())
        for counts in (a, b):
            self.assertEqual(list(sorted(counts.values())), [6]*32)
            for j in range(2):
                self.assertEqual(Counter(pair[j] for pair in counts), dict.fromkeys(range(8), 4))

    def test_expectation_and_derivative(self):
        data = self.data
        pair, _, _, hard = Run(self.net, 6201, "ste", "cpu").routes(data)
        answer = data["answer"]
        ref = losses(self.net, read(self.net, pair, hard), answer).mean()
        torch.testing.assert_close(expectation(self.net, pair, hard, answer), ref)
        p = torch.rand_like(hard, requires_grad=True)
        grad, = torch.autograd.grad(expectation(self.net, pair, p, answer), p)
        lo, hi = p.detach().clone(), p.detach().clone()
        lo[2, 1, 0], hi[2, 1, 0] = 0, 1
        delta = expectation(self.net, pair, hi, answer)-expectation(self.net, pair, lo, answer)
        torch.testing.assert_close(grad[2, 1, 0], delta, atol=1e-6, rtol=1e-4)

    def test_constraints_and_edits(self):
        panels = {k: encode(self.rows, False, "cpu", k) for k in ("original", "request", "tag", "joint")}
        for arm in ARMS:
            run = Run(self.net, 6201, arm, "cpu")
            old = identity(run.policy)
            run.update(self.data)
            self.assertEqual(identity(run.policy) == old, arm in ("fixed", "oracle"))
            result = evaluate(run, panels)
            if arm == "exclusive":
                self.assertEqual(result["membership"], 0)
            if arm == "whole":
                mask = run.routes(self.data)[-1]
                self.assertTrue(torch.equal(mask, mask[..., :1].expand_as(mask)))
            if arm == "oracle":
                self.assertEqual(result["routes"], 8)
                self.assertEqual(result["edits"]["request"]["route_flips"], [8, 0])
                self.assertEqual(result["edits"]["joint"]["flips"], [0, 0])
