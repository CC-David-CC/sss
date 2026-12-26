import unittest

import torch

from sss.suites.ascii_school.dnpa_pairs import panels
from .dnpa_probe import agreement, credit_probe, development, intervene, inverse_tokens, passes
from .dnpa_student import Predictors, Student, batch, observe
from .dnpa_train import credit, schedule


class ProbeTest(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(6101)
        self.net, self.heads = Student().eval(), Predictors()
        tables = panels(12, 12, 12)["heldout"]
        self.tasks = batch(tables, "cpu")
        self.pairs = development(tables, "cpu")

    def test_metrics_and_undefined_cosine(self):
        x = torch.tensor([[1., 0.], [0., 0.]])
        same = agreement(x, x)
        self.assertEqual((same["ratio"], same["cosine"], same["defined"]), (0., 1., 1))
        self.assertEqual(agreement(-x, x)["opposite"], 1)
        self.assertIsNone(agreement(torch.zeros_like(x), x)["cosine"])
        self.assertIsNone(agreement(x, torch.zeros_like(x))["ratio"])

    def test_read_only_single_shared_unseen_fanout(self):
        self.heads.count.fill_(100)
        for mode in ("fixed", "ste"):
            rows = credit_probe(self.net, self.heads, self.tasks, mode, self.pairs[0]["key"])
            for case in ("single", "shared", "triple"):
                for key in ("zero", "mean", "linear", "dni", "gated", "shifted"):
                    self.assertEqual(rows[case][key]["ratio"], 1.)
            self.assertTrue(all(p.grad is None for p in self.net.parameters()))
            self.assertEqual(int(self.heads.count), 100)

    def test_causal_pairs_and_forced_depth(self):
        data, inverse = self.pairs
        plain = data["original"]["answer"][:, 0]
        self.assertTrue(torch.equal(plain, inverse_tokens(data["ids"]["answer"][:, 0], inverse)))
        result, hits = intervene(self.net, "fixed", data, inverse)
        self.assertEqual(len(hits), 12)
        for label in ("order", "irrelevant"):
            self.assertEqual(result[label]["flips"], 0)
        self.assertEqual(result["ids"]["route_changes"], [0] * 3)
        self.assertGreater(sum(result["needed"]["retrieved_changes"]), 0)
        rows = passes(self.net, self.tasks, "fixed")
        self.assertEqual([r["route"] for r in rows], [24, 16, 8])

    def test_scale_and_noise_and_frozen_schedule(self):
        self.assertEqual(schedule(1, 64, 2), schedule(1, 64, 3)[:2])
        _, _, parts, _, _ = observe(self.net, self.tasks, "fixed", False)
        pred = {"conditioned": torch.randn_like(parts)}
        target = pred["conditioned"].mean(1)
        exact = parts.mean(1)
        for arm in ("scale", "noise"):
            update = credit(arm, parts, pred)
            torch.testing.assert_close(update.norm(), target.norm())
        torch.testing.assert_close((update * exact).sum(), (target * exact).sum())
        self.assertIsNone(credit("zero", parts, pred))
