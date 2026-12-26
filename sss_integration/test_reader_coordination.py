import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .reader_budget_run import practice
from .reader_coordination import effect, evaluate, summary
from .reader_retarget import batch, cases
from .structured_teaching import Learner


class CoordinatedRuns(unittest.TestCase):
    def test_order_and_paired_uncertainty(self):
        slots = torch.zeros(2, 4, 8, dtype=torch.bool)
        slots[0, 0] = True
        slots[1, 1, :4] = slots[1, 2, 4:] = True
        self.assertEqual(summary(slots), dict(switched=4, slots=[1, 1, 0, 0], relation=4))
        slots[0, 1, 1] = True
        with self.assertRaises(ValueError):
            summary(slots)
        x = torch.tensor([True, False]*48)
        self.assertEqual(effect(x, ~x, 2), dict(delta=0, retained=0, gained=48, lost=48, low=0, high=0))

    def test_no_unselected_revisit(self):
        torch.manual_seed(7692)
        net = Learner(True, 32, 64, 4, 8).eval()
        data = panels(24, 24)
        # Independent practice examples, never drawn from the assessment list.
        from sss.suites.ascii_school.structured_teaching import graph_at, variants
        groups = [variants(*graph_at("practice", i, 0), i) for i in (256008, 256009)]
        weights, _ = practice(net, *batch(cases(groups), "cpu")[:2])
        args = batch(cases(data["validation"][:4]), "cpu")
        from unittest.mock import patch
        from .reader_budget import revisit
        with patch(__package__+".reader_coordination.revisit", wraps=revisit) as actual:
            result = evaluate(net, *args[:3], weights)
        self.assertEqual(actual.call_count, 2)
        self.assertEqual(result["reruns"], 16)
        self.assertLess(result["max_deviation"], 0.0001)
        self.assertEqual(result["controls"]["scan"], 4)
        for name in ("order", "bundle", "opposite", "random_table", "wrong", "best_bundle"):
            self.assertEqual(result["scores"][name]["switched"], 0)
        self.assertEqual(result["scores"]["bundle"]["slots"], [2, 0, 0, 0])
        self.assertGreaterEqual(result["scores"]["best"]["answers"], result["scores"]["best_bundle"]["answers"])
