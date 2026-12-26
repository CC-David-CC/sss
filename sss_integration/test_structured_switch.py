from copy import deepcopy
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_delayed import readout
from .structured_probe import observe
from .structured_switch import ARMS, STEPS, compare, features, minibatch, practice_losses
from .structured_teaching import Learner, batch, objective


class Switch(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7310)
        self.net = Learner(True, 32, 64, 4, 4).eval()
        self.val = panels(24, 24)["validation"][:8]
        self.data = {k: batch([g[k] for g in self.val], "cpu") for k in self.val[0]}

    def examine(self, old, stored):
        native = observe(self.net, self.val, "cpu")
        native["trace"], native["trace_groups"] = readout(self.net, self.val, "cpu")
        return compare(self.net, old, stored, self.data, native, "cpu")

    def test_stream_at_fork(self):
        bank = self.data["original"]
        ids = [i % 8 for i in range(8*768)]+list(reversed(range(8)))
        for step in (0, 767, 768):
            for x, y in zip(bank, minibatch(bank, ids, step), strict=True):
                self.assertTrue(torch.equal(x if step < 768 else x.flip(0), y))
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            minibatch(bank, ids[:-1], 768)

    def test_diagonal_and_head_change(self):
        old = deepcopy(self.net).requires_grad_(False)
        pin = identity(old)
        saved = features(old, self.data)
        row = self.examine(old, saved)
        self.assertEqual(row["old_features"], row["old_readout"])
        self.assertEqual(row["current"]["masks"], row["old_readout"]["masks"])
        self.assertEqual(row["movement"]["prompt"], 0)
        self.assertEqual(row["current"]["direct"]["oracle"]["groups"], len(self.val))
        with torch.no_grad():
            self.net.trace.weight.neg_()
        changed = self.examine(old, saved)
        self.assertEqual(changed["old_readout"], row["old_readout"])
        self.assertEqual(changed["old_features"]["loss"], changed["current"]["loss"])
        self.assertNotEqual(changed["old_features"]["loss"], row["old_features"]["loss"])
        self.assertEqual(identity(old), pin)

    def test_loss_and_budget(self):
        data = self.data["original"]
        x, y, support, matches = data
        losses = practice_losses(self.net, [data])
        stages = self.net(x, y[:, 0])
        _, _, target = objective(stages, y, support, matches, True)
        self.assertAlmostEqual(sum(t[-1] for t in losses)/len(losses), float(target), places=5)
        self.assertEqual(STEPS[3:], (768, 769, 772, 784, 832, 896, 960, 1152))
        self.assertEqual(len(set(ARMS)), 5)
        self.assertIn("packet_off", ARMS)
        with self.assertRaises(ValueError):
            features(self.net.train(), self.data)
