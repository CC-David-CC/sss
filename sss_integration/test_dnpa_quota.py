from collections import Counter
import unittest

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.dnpa_quota import order, SCHEDULES
from sss.suites.ascii_school.dnpa_share import design, SEEDS
from .dnpa_share import QuotaRun


class QuotaTests(unittest.TestCase):
    def test_balanced_practice(self):
        for seed in SEEDS + (6199,):
            indices = order(seed)
            self.assertEqual(sorted(indices), list(range(1536)))
            for i in range(0, 1536, 16):
                cells = [design("practice", j//192)[j % 192] for j in indices[i:i+16]]
                counts = Counter((tag, op) for tag, _, op in cells)
                self.assertEqual((len(counts), set(counts.values())), (8, {2}))

    def setUp(self):
        self.tag = torch.tensor([[0], [1]]*8)
        self.data = {"operation": torch.tensor([[0, 0], [0, 1], [1, 0], [1, 1]]).repeat_interleave(4, 0)}
        self.features = F.one_hot(2*self.data["operation"]+self.tag, 4).float()

    def test_fixed_access_and_free_decisions(self):
        for schedule in SCHEDULES:
            run = QuotaRun(None, 6202, schedule+"_exact", "cpu")
            decisions = []
            for t in range(17):
                run.step = t
                opened, p = run.decide(self.data, self.tag, self.features, True)
                free, _ = run.decide(self.data, self.tag, self.features, False)
                self.assertEqual(int(free.sum()), 16)
                self.assertEqual(float(p.detach().sum()), 16)
                decisions.append(int(opened.sum()))
            self.assertEqual((sum(decisions[:16]), decisions[-1]), (256, 16))

    def test_exact_marginal_gradient_and_constant_credit(self):
        run = QuotaRun(None, 6202, "free_exact", "cpu")
        gates = run.policy.gates
        with torch.no_grad():
            gates.copy_(torch.randn_like(gates))
        _, prob = run.decide(self.data, self.tag, self.features, True)
        signal = torch.randn_like(prob)
        subset_losses = torch.stack([(signal*(self.features*pair).sum(-1)).mean(0)
                                     for pair in run.allocations])
        reference = (((gates @ run.allocations.T).softmax(-1)*subset_losses.T).sum(-1)).mean()
        actual, = torch.autograd.grad(run.gate_loss(signal, prob), gates, retain_graph=True)
        exact, = torch.autograd.grad(reference, gates)
        torch.testing.assert_close(actual, exact, rtol=1e-5, atol=1e-6)
        zero, = torch.autograd.grad(run.gate_loss(torch.full_like(prob, .37), prob), gates)
        self.assertEqual(float(zero.abs().sum()), 0.)
