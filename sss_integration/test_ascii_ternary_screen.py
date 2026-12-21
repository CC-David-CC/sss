import unittest

import torch

from .ascii_packed import expand_ternary, ternary
from .ascii_ternary_screen import RULES, Screen, encode_group


class ScreenTests(unittest.TestCase):
    def test_refit(self):
        x = torch.tensor([[1.0, -0.75, 0.5, -0.5] + [0.0] * 28, [0.0] * 32])
        orig = ternary(x)
        for rule in RULES:
            gen = torch.Generator().manual_seed(100)
            p = encode_group(x, rule, gen)
            y = expand_ternary(p)
            self.assertTrue(torch.isfinite(y).all())
            self.assertEqual(float(y[1].abs().sum()), 0.0)
            if rule.startswith("nearest"):
                self.assertTrue(torch.equal(p["data"], orig["data"]))
                self.assertEqual(
                    float(y[0, 0]), 0.875 if rule.endswith("refit") else 1.0
                )
                self.assertEqual(float(y[0, 2]), 0.0)
            if rule.endswith("refit"):
                self.assertAlmostEqual(float(((x - y) * y.sign()).sum()), 0.0, places=5)
        with self.assertRaises(ValueError):
            encode_group(x, "random-max", None)
        with self.assertRaises(ValueError):
            encode_group(x, "other", None)

    def test_paired_assignments(self):
        x = torch.linspace(-1, 1, 4096).view(128, 32)

        def packet(rule):
            return encode_group(x, rule, torch.Generator().manual_seed(979))

        for assign in ("nearest", "random"):
            p, q = packet(assign + "-max"), packet(assign + "-refit")
            self.assertTrue(torch.equal(p["data"], q["data"]))
            self.assertLessEqual(
                (expand_ternary(q) - x).square().sum(),
                (expand_ternary(p) - x).square().sum(),
            )
        self.assertFalse(
            torch.equal(packet("random-max")["data"], packet("nearest-max")["data"])
        )

    def test_restart(self):
        def build(rule):
            return Screen(torch.nn.Linear(32, 4, bias=False), 4201, rule)

        x = torch.tensor([[-0.75, 0.75] * 16] * 4)
        for rule in RULES:
            one = build(rule)
            one.params["weight"].data.copy_(x)
            rng = one.gen.get_state()
            one.encode(initial=True)
            self.assertTrue(torch.equal(rng, one.gen.get_state()))
            self.assertTrue(torch.equal(x, expand_ternary(one.codes["weight"])))
            two = build(rule)
            two.restore(one.save())
            with self.assertRaises(ValueError):
                build(RULES[(RULES.index(rule) + 1) % 4]).restore(one.save())
            one.expand()
            for o in (one, two):
                o.params["weight"].data[:, 3:9].mul_(0.65)
                o.encode()
            for k in ("data", "scale"):
                self.assertTrue(
                    torch.equal(one.codes["weight"][k], two.codes["weight"][k])
                )
            self.assertTrue(torch.equal(one.gen.get_state(), two.gen.get_state()))
