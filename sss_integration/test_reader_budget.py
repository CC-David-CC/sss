import unittest

import torch

from sss.suites.ascii_school.reader_budget import allocations
from sss.suites.ascii_school.structured_teaching import panels
from .reader_budget import decide, features, fit, locate, revisit
from .reader_retarget import addresses, batch, cases, predicted
from .structured_teaching import Learner


class SelectiveWrites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        groups = panels(24, 24)["validation"][:4]
        cls.x = batch(cases(groups), "cpu")[0]

    def test_signed_and_flat(self):
        z = torch.zeros(64, 32)
        z[16:32, 0] = z[48:, 0] = 3
        inputs = features(self.x, z)
        gain = torch.tensor(([1]*16+[-1]*16)*2)
        w = fit(inputs, gain)
        decisions, scores = decide(inputs, w)
        for v in decisions.values():
            self.assertEqual(int(v.sum()), 16)
            self.assertTrue(all(v[list(b)].sum() == 1 for b in allocations(64)))
        self.assertTrue(torch.equal(scores["swapped"], scores["joint"][torch.arange(64) ^ 16]))
        self.assertEqual(int(gain[decisions["joint"]].sum()), 16)
        self.assertEqual(int(gain[decisions["swapped"]].sum()), -16)
        self.assertEqual(int(gain[decisions["confidence"]].sum()), 16)
        flat, _ = decide(inputs, fit(inputs, torch.zeros(64)))
        self.assertTrue(torch.equal(flat["joint"], flat["random"]))
        self.assertTrue(torch.equal(flat["swapped"], flat["joint"][torch.arange(64) ^ 16]))
        with self.assertRaises(ValueError):
            fit(inputs, gain*2)

    @torch.inference_mode()
    def test_selective_execution_matches_full(self):
        torch.manual_seed(7687)
        net = Learner(True, 32, 64, 4, 8).eval()
        blocks = self.x.split(8)
        ranks, banks = zip(*(locate(net, x) for x in blocks), strict=True)
        scores = torch.cat(ranks)
        donor = torch.arange(len(self.x)) ^ 3
        full = [predicted(net, x, r, "dual") for x, r in zip(blocks, ranks, strict=True)]
        expected = [torch.cat(parts) for parts in zip(*full, strict=True)]
        rows = torch.tensor([0, 9, 5, 18, 35, 29, 53, 61])
        selected = revisit(net, self.x[rows], self.x[donor[rows]], torch.cat(banks)[donor[rows]],
                           addresses(scores, "dual")[rows])
        self.assertTrue(torch.equal(selected[0], expected[0][rows]))
        torch.testing.assert_close(selected[1], expected[1][rows])
        self.assertFalse(any(m._forward_hooks for m in net.modules()))

    def test_no_validation_answers_in_allocation(self):
        from .reader_budget_run import evaluate, practice
        torch.manual_seed(7688)
        net = Learner(True, 32, 64, 4, 8).eval()
        bank = panels(24, 24)
        from sss.suites.ascii_school.structured_teaching import graph_at, variants
        train = [variants(*graph_at("practice", i, 0), i) for i in (256008, 256009)]
        x, y, *_ = batch(cases(train), "cpu")
        weights, training = practice(net, x, y)
        self.assertEqual(sum(training["gains"]), 32)
        x, y, support, _ = batch(cases(bank["validation"][:4]), "cpu")
        data = evaluate(net, x, y, support, weights)
        self.assertEqual(data["reruns"], 16)
        self.assertEqual(data["controls"]["scan"], 4)
        self.assertLess(data["max_deviation"], .0001)
        scores = data["scores"]
        self.assertEqual(scores["joint"]["relation"], scores["swapped"]["relation"])
        for k, r in scores.items():
            if "by_gain" in r:
                self.assertEqual(sum(r["by_gain"]), 16)
                if k != "wrong":
                    self.assertLessEqual(scores["worst"]["answers"], r["answers"])
                    self.assertLessEqual(r["answers"], scores["best"]["answers"])
        self.assertFalse(any(m._forward_hooks for m in net.modules()))
