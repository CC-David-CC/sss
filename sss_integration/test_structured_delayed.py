"""CPU checks for the fixed continuation experiment. No trained weights required."""

import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_calibration import order
from .structured_delayed import BRANCHES, STEPS, branch_at_fork, optimizer, readout
from .structured_smoke import train
from .structured_teaching import Learner, batch


class DelayedTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = panels(24, 24)
        cls.data = batch([r["original"] for r in cls.groups["practice"][:8]], "cpu")

    def test_four_forks_share_weights(self):
        initial, after = set(), {}
        for name in BRANCHES[:4]:
            torch.manual_seed(7192)
            model = Learner(True, 32, 64, 4, 4)
            model.taught = True
            opt = optimizer(model)
            train(model, opt, self.data)
            before = identity(model)
            initial.add(before)
            chosen = branch_at_fork(model, opt, name)
            self.assertEqual(identity(model), before)
            self.assertEqual(chosen is opt, name in ("continue", "loss_only"))
            self.assertEqual(bool(chosen.state), chosen is opt)
            self.assertEqual(model.taught, name in ("continue", "restart_taught"))
            self.assertEqual({id(x) for x in model.parameters()},
                             {id(x) for g in chosen.param_groups for x in g["params"]})
            train(model, chosen, self.data)
            self.assertEqual(bool(model.trace.weight.grad.abs().sum()), model.taught)
            self.assertTrue(all(layer.qkv.weight.grad.abs().sum() for layer in model.layers))
            after[name] = identity(model)
        self.assertEqual(len(initial), 1)
        self.assertEqual(len(set(after.values())), 4)

    def test_schedule(self):
        ids = order(7310, False, STEPS[-1]//96)
        self.assertEqual(ids[:6144], order(7310, False))
        self.assertEqual(len(ids), 98304)
        for start in range(0, len(ids), 768):
            self.assertEqual(sorted(ids[start:start+768]), list(range(768)))

    def test_no_eval_learning(self):
        net = Learner(True, 32, 64, 4, 4)
        old = identity(net)
        first, all_rows = readout(net, self.groups["validation"], "cpu")
        self.assertTrue(0 <= all_rows <= first <= 24)
        self.assertEqual(old, identity(net))
        self.assertTrue(all(param.grad is None for param in net.parameters()))
        net.layers[0].qkv.weight.requires_grad_(False)
        with self.assertRaisesRegex(ValueError, "trainable"):
            optimizer(net)

    def test_extension_keeps_prefix_and_rejects_drift(self):
        from .structured_delayed import POST_FIT, check_extension, extension_parent
        self.assertEqual(POST_FIT[:len(STEPS)], STEPS)
        self.assertEqual(POST_FIT[-1], 49152)
        ids = order(7310, False, 512)
        for branch in ("continue", "full_ft"):
            previous = extension_parent(branch, ids)
            self.assertEqual(len(previous), 12)
            ref = previous[-1]
            row = dict(ref, stages=[ref])
            check_extension(row, ref)
            for field in ("model", "fit", "trace_groups", "practice", "patches"):
                with self.assertRaisesRegex(ValueError, "post-fit"):
                    check_extension(dict(row, **{field: None}), ref)
        for branch, schedule in (("loss_only", ids), ("full_ft", ids[1:])):
            with self.assertRaises(ValueError):
                extension_parent(branch, schedule)
