"""Check the cadence observer, including an exact counter run without the hook."""

import unittest
from copy import deepcopy

import torch

from sss_integration.learned import conditional_cadence as obs

c = obs.c


class TraceReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.configure()
        cls.practice = c.symbolic("practice")

    def test_observer_preserves_optimizer_and_all_samples(self):
        seq = c.lesson(8212, 384)
        left, original = c.start("aligned", 8212)
        right, observed = c.start("aligned", 8212)
        panel = self.practice
        classes = obs.classify(panel)
        times = []

        def collect(at):
            row = obs.measure(right, panel, classes)
            score, _ = c.evaluate(right, panel)
            self.assertEqual(score["answers"], sum(n for n, _, _ in row["action"]))
            self.assertEqual(score["helper"], sum(n for n, _, _ in row["row"]))
            times.append(at)

        c.train(left, original, panel, seq, "shuffled", 0, 384)
        obs.replay_interval(right, observed, panel, seq, "shuffled", 0, 384, collect)
        self.assertEqual(times, [96, 192, 288, 384])
        self.assertTrue(right.training)
        self.assertTrue(obs.same(left.state_dict(), right.state_dict()))
        self.assertTrue(obs.same(original.state_dict(), observed.state_dict()))
        changed = deepcopy(observed.state_dict())
        changed["state"][0]["exp_avg"].add_(0.1)
        self.assertFalse(obs.same(original.state_dict(), changed))
        self.assertFalse(obs.same(torch.ones(2), torch.ones(2).double()))
        self.assertEqual((obs.READINGS[0], obs.READINGS[-1], len(obs.READINGS)),
                         (24576, 49152, 257))

    def test_gap_signs_and_tie_break(self):
        idx = tuple(torch.tensor([i]) for i in range(4))
        x = torch.tensor([[1., 0.], [1., 1.], [2., -1.], [3., 3.]])
        out = obs.stats(x, torch.tensor([0, 1, 1, 0]), idx)
        self.assertEqual(out, [[1, 1., 1.], [0, 0., 0.], [0, -3., -3.], [1, 0., 0.]])
        x[0, 1] = float("nan")
        with self.assertRaises(ValueError):
            obs.stats(x, torch.tensor([0, 1, 1, 0]), idx)

    def test_no_hooks_left_on_failure(self):
        net, opt = c.start("aligned", 8213)
        seq = c.lesson(8213, 192)
        calls = []

        def broken(step):
            net.eval()
            calls.append(step)
            raise RuntimeError("test observer")

        with self.assertRaisesRegex(RuntimeError, "test observer"):
            obs.replay_interval(net, opt, self.practice, seq, "action", 0, 192, broken)
        self.assertTrue(net.training)
        c.train(net, opt, self.practice, seq, "action", 96, 192)
        self.assertEqual(calls, [96])
