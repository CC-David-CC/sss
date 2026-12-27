from copy import deepcopy
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import MASK
from .reader_address import update
from .reader_context import (ARMS, advance, encode, initialized, measure, order, packing,
                             predict, problem, take)


class ContextMath(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        a, b, _ = problem()
        cls.practice = encode(a, "cpu")
        cls.banks = {k: encode(v[:len(v)//24], "cpu") for k, v in b.items()}

    def setUp(self):
        self.net, self.opt = initialized(7612, False, "cpu", True)
        self.batch = take(self.practice, torch.tensor(order(7612, 96)[0]))

    def test_control_update_matches_unmodified_route(self):
        for width in (1, 8):
            model, opt = initialized(7612, False, "cpu", True)
            ref, baseline = initialized(7612, False, "cpu", True)
            a = update(ref, baseline, self.batch, "route")
            with packing(model, width, False):
                b = advance(model, opt, self.batch)
            torch.testing.assert_close(a[[0, 1, 5, 2]], b[:4])
            for p, q in zip(model.parameters(), ref.parameters(), strict=True):
                torch.testing.assert_close(p, q, atol=3e-7, rtol=1e-5)
                for key in ("exp_avg", "exp_avg_sq", "step"):
                    torch.testing.assert_close(opt.state[p][key], baseline.state[q][key])

    def test_causal_boundaries(self):
        x, _, y, _, _ = self.batch
        prev = y[:, 0].clone()
        for name, (width, visible) in ARMS.items():
            with self.subTest(name=name), packing(self.net, width, visible), torch.no_grad():
                a = self.net(x, None, prev)[-1][0]
                changed = x.clone()
                changed[1:] = 0
                b = self.net(changed, None, prev)[-1][0]
                self.assertTrue(torch.equal(a[0], b[0]))
                altered = prev.clone()
                altered[0] = MASK
                c = self.net(x, None, altered)[-1][0]
                self.assertTrue(torch.equal(a[0, 0], c[0, 0]))
                self.assertFalse(torch.equal(a[0, 1], c[0, 1]))
                self.assertEqual(torch.equal(a[1, 0], c[1, 0]), not visible)
                self.assertTrue(torch.equal(a[width:], c[width:]))

    def test_no_gold_target_soft_or_hard(self):
        for name, width in (("none", 1), ("related1", 2), ("related3", 4), ("related7", 8)):
            bank = self.banks[name]
            altered = deepcopy(bank)
            altered[2][width-1::width] = 0
            previous = []
            hook = self.net.register_forward_pre_hook(lambda m, args: previous.append(args[2].clone()))
            try:
                pred, p = predict(self.net, bank, width)
            finally:
                hook.remove()
            self.assertTrue((previous[0][width-1::width] == MASK).all())
            self.assertTrue(torch.equal(previous[1][width-1::width], pred[:, 0]))
            other, q = predict(self.net, altered, width)
            self.assertTrue(torch.equal(pred, other) and torch.equal(p, q))

    def test_hand_computed_route_mass(self):
        layer = self.net.layers[1]
        q, k, v = [torch.zeros(8, 4, 100, 8) for _ in range(3)]
        for width, visible in ARMS.values():
            with packing(self.net, width, visible):
                _, routes, _ = layer.sequence(q, k, v, 24)
                for i in range(8):
                    expected = 4/(99+100*(i % width if visible else 0))
                    torch.testing.assert_close(routes[i], torch.full_like(routes[i], expected))

    def test_counts_and_cleanup(self):
        scores, pairs, _ = measure(self.net, self.banks, True)
        self.assertEqual(len(scores), 9)
        self.assertEqual(len(pairs), 11)
        for name, pair in pairs.items():
            a, b = name.split("->")
            self.assertEqual(sum(pair[k] for k in ("kept", "lost", "gained", "neither")), 4)
            self.assertEqual(pair["kept"]+pair["lost"], scores[a]["exact"])
            self.assertEqual(pair["kept"]+pair["gained"], scores[b]["exact"])
        with self.assertRaises(ValueError), packing(self.net, 8, True):
            self.net(self.batch[0][:1], None, self.batch[2][:1, 0])
        self.assertFalse(any("sequence" in vars(layer) for layer in self.net.layers))
        with self.assertRaises(ValueError), packing(self.net, 3, True):
            pass
