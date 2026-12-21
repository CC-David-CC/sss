import unittest

import torch

from sss_integration.ascii_packed import expand_three_bit, three_bit
from tools.residual.q3_reversal import RULES, quant, trial


class Reversal(unittest.TestCase):
    def test_rule(self):
        x = torch.randn(12, 32, generator=torch.Generator().manual_seed(3))
        x[0] = 0
        for rule in RULES:
            gen = lambda: torch.Generator().manual_seed(71)
            a = expand_three_bit(
                three_bit(x, gen() if rule.startswith("random") else None)
            )
            b = quant(x, rule, gen())
            if rule.endswith("max"):
                self.assertTrue(torch.equal(a, b))
            else:
                self.assertLessEqual(
                    float((x - b).norm()), float((x - a).norm()) + 1e-6
                )
        rows = list(trial(torch.ones(4, 32), 1))
        self.assertEqual(len(rows), 18)
        self.assertTrue(
            all(r["balance"] < 1e-5 for r in rows if r["rule"].endswith("+carry"))
        )
        self.assertTrue(all(r["error"] < 1e-6 for r in rows if r["pattern"] == "zero"))
