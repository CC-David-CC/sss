from copy import deepcopy
import unittest

import torch

from .dnpa_regularization import full_match
from .reader_averaging import HIGH, LOW, RULES, STEPS, commit, draws, encode, rate, replicas, step, take
from .reader_ordered import update
from .structured_delayed import optimizer


class Updates(unittest.TestCase):
    def test_opposite_signs_and_decay(self):
        for rule, sign in zip(RULES, (1, -1), strict=True):
            nets = [torch.nn.Linear(1, 1, bias=False, dtype=torch.float64) for _ in range(3)]
            opts = [optimizer(n) for n in nets[:1 if rule == "mean_gradient" else 3]]
            for net, g in zip(nets, (.1, .1, -.9), strict=True):
                net.weight.detach().fill_(1)
                net.weight.grad = torch.full_like(net.weight, g)
            commit(nets, opts, rule)
            grad = [.1, .1, -.9] if rule == "mean_delta" else [(.2-.9)/3]
            delta = -HIGH*(.01 + sum(g/(abs(g)+1e-8) for g in grad)/len(grad))
            self.assertGreater(sign*delta, 0)
            for net in nets:
                self.assertAlmostEqual(net.weight.item(), 1+delta, places=12)
                self.assertIsNone(net.weight.grad)
            with self.assertRaises(ValueError):
                commit(nets, opts*3, rule)

    def test_linear_controls(self):
        rates = [rate(i) for i in range(STEPS)]
        self.assertEqual((rates[0], rates[-1]), (HIGH, LOW))
        self.assertAlmostEqual(sum(rates)/STEPS, .0001875)
        self.assertTrue(all(a > b for a, b in zip(rates, rates[1:])))
        for i in (-1, STEPS):
            with self.assertRaises(ValueError):
                rate(i)

    @classmethod
    def setUpClass(cls):
        cls.banks = [encode(v[:24], "cpu") for v in draws(7612)]

    def test_delta_matches_independent_ordered_steps(self):
        nets, opts = replicas(7612, "mean_delta", "cpu", True)
        refs, histories = replicas(7612, "mean_delta", "cpu", True)
        for i in range(3):
            old = deepcopy(refs[0].state_dict())
            for r, opt, bank in zip(refs, histories, self.banks, strict=True):
                opt.param_groups[0]["lr"] = rate(i)
                update(r, opt, take(bank, slice(i*8, i*8+8)), "both")
            states = [r.state_dict() for r in refs]
            expected = old.copy()
            for k, v in old.items():
                expected[k] = v + sum(s[k]-v for s in states)/3
            step(nets, opts, "mean_delta", self.banks, i)
            for n, ref, opt, check in zip(nets, refs, opts, histories, strict=True):
                torch.testing.assert_close(n.state_dict(), expected, atol=0, rtol=0)
                self.assertTrue(full_match(opt.state_dict(), check.state_dict()))
                ref.load_state_dict(expected)
        self.assertFalse(full_match(opts[0].state_dict(), opts[1].state_dict()))

    def test_mean_gradient_matches_reference(self):
        nets, opts = replicas(7612, "mean_gradient", "cpu", True)
        ref = deepcopy(nets[0])
        opt = optimizer(ref)
        for i in range(3):
            grads = []
            for bank in self.banks:
                # Capture the clipped derivative from the established SSS update.
                def capture(o, args, kwargs):
                    grads.append([p.grad.clone() for p in ref.parameters()])
                shadow = optimizer(ref)
                shadow.param_groups[0]["lr"] = 0.
                with shadow.register_step_pre_hook(capture):
                    update(ref, shadow, take(bank, slice(i*8, i*8+8)), "both")
            opt.param_groups[0]["lr"] = rate(i)
            for p, gs in zip(ref.parameters(), zip(*grads, strict=True), strict=True):
                p.grad = sum(gs)/3
            opt.step()
            step(nets, opts, "mean_gradient", self.banks, i)
            for n in nets:
                self.assertTrue(full_match(ref.state_dict(), n.state_dict()))
            self.assertTrue(full_match(opt.state_dict(), opts[0].state_dict()))

    def test_split_state_after_one_step(self):
        for rule in RULES:
            nets, opts = replicas(7612, rule, "cpu", True)
            step(nets, opts, rule, self.banks, 0)
            saved = deepcopy((nets[0].state_dict(), [o.state_dict() for o in opts]))
            step(nets, opts, rule, self.banks, 1)
            new, histories = replicas(7612, rule, "cpu", True)
            for n in new:
                n.load_state_dict(saved[0])
            for o, s in zip(histories, saved[1], strict=True):
                o.load_state_dict(s)
            step(new, histories, rule, self.banks, 1)
            for a, b in zip((*nets, *opts), (*new, *histories), strict=True):
                self.assertTrue(full_match(a.state_dict(), b.state_dict()))
