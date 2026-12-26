from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_address import tables, order
from sss.suites.ascii_school.reader_compose import training
from .dnpa_regularization import full_match
from .reader_address import costs, fields, metrics, observe, run, update
from .reader_compose import Composer, encode
from .reader_credit import update as screen
from .structured_delayed import optimizer


class Address(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = training(tables(), True)
        cls.batch = encode([data[i] for i in order(7612)[:8]], "cpu")

    def test_prompt_preserves_outside_mass_and_causality(self):
        proj = torch.zeros(2, 100, 3*32)
        prob = fields(proj, 4)
        self.assertEqual(prob.shape, (2, 4, 24, 4))
        self.assertTrue(torch.allclose(prob, torch.full_like(prob, 1/99)))
        proj[:, 99] = 1000
        self.assertTrue(torch.equal(fields(proj, 4), prob))
        with self.assertRaises(ValueError):
            fields(proj[:, :99], 4)

    def test_field_identity_shift_and_gradient(self):
        x, _, y, loc, _ = self.batch
        net = Composer(False, 32, 64, 4, 8)
        stages, routes = observe(net, x, y[:, 0])
        self.assertFalse(net.layers[3].qkv._forward_hooks)
        _, changed = observe(net, x, y[:, 0].roll(1))
        self.assertTrue(full_match(routes, changed))
        self.assertTrue(full_match(stages, net(x, None, y[:, 0])))
        self.assertFalse(torch.equal(routes["payload"], routes["relation"]))
        row = loc[:, 0]
        raw = costs(routes, row)
        shifted = costs(routes, row.roll(1))
        self.assertEqual(tuple(raw), metrics(False))
        for k in routes:
            self.assertTrue(torch.equal(raw[k+"_shift"], shifted[k]))
            g, late = torch.autograd.grad(raw[k], (net.layers[0].qkv.weight, net.layers[4].qkv.weight),
                                          retain_graph=True, allow_unused=True)
            self.assertTrue(torch.isfinite(g).all() and g.abs().sum() > 0)
            self.assertIsNone(late)

    def test_preserves_screen_updates(self):
        for packet in (False, True):
            for signal in ("baseline", "route", "route_shift"):
                a = Composer(packet, 32, 64, 4, 8)
                b = deepcopy(a)
                left, right = optimizer(a), optimizer(b)
                screen(a, left, self.batch, signal)
                out = update(b, right, self.batch, signal)
                self.assertEqual(out.numel(), 5+len(metrics(packet)))
                self.assertTrue(full_match(a.state_dict(), b.state_dict()))
                self.assertTrue(full_match(left.state_dict(), right.state_dict()))
        with self.assertRaises(ValueError):
            update(b, right, self.batch, "payload")

    def test_split_restart_and_seed(self):
        with TemporaryDirectory() as d:
            f = BytesIO()
            report = run(Path(d)/"sequence_payload", "sequence_payload", 7614, "cpu", True, f)
            self.assertEqual(sha256(f.getvalue()).hexdigest(), report["sha256"])
            f.seek(0)
            state = torch.load(f, weights_only=True)
            self.assertEqual(state["cursor"], 2)
            self.assertEqual(state["design"]["seed"], 7614)
            self.assertEqual(state["model"], report["design"]["restart"]["model"])
            self.assertEqual(report["design"]["metrics"][5:], list(metrics(False)))
            with self.assertRaises(ValueError):
                run(Path(d)/"invalid", "packet_route", 7611, "cpu", True)
