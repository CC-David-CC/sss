"""Control parity, synthetic calls and restart. No archived model required."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.learned.curriculum import bank
from sss.suites.ascii_school.learned.slot_learning import identify
from ..dnpa_probe import identity
from ..dnpa_regularization import full_match
from .controller import Census, execute, fresh_policy, learn, lesson, requests
from .evaluate import evaluate, require_equal
from .online import census
from .saves import restore, save
from .slot_learning import AttentionCounts, SlotObjective, slot_loss
from .test_system import MockCall
from .train import SPLITS, child, identify as control


class SlotLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.use_deterministic_algorithms(True)
        cls.episodes = bank("practice", binary=True)[:1]
        cls.net = MockCall()
        cls.initial = identity(cls.net)
        one, _ = census(cls.net, cls.episodes)
        cls.tape = Census(one.tokens.repeat(64, 1, 1, 1, 1, 1, 1))
        cls.data, cls.order = lesson(7612, "binary", 258)

    def tearDown(self):
        self.assertEqual(identity(self.net), self.initial)
        self.assertTrue(all(p.grad is None for p in self.net.parameters()))

    def test_one_contribution_per_reached_choice(self):
        a = torch.zeros((3, 2), requires_grad=True)
        b = torch.zeros((1, 2), requires_grad=True)
        loss, count = slot_loss([(torch.tensor([True]*3), a), (torch.tensor([False, True, False]), b)])
        self.assertEqual(count, 4)
        self.assertAlmostEqual(float(loss.detach()), math.log(2), places=6)
        loss.backward()
        torch.testing.assert_close(a.grad, torch.tensor([[-.125, .125]]*3))
        torch.testing.assert_close(b.grad, torch.tensor([[.125, -.125]]))
        with self.assertRaises(ValueError):
            slot_loss([(torch.tensor([True, False, True]), a)])

    def test_never_override(self):
        model, _ = fresh_policy(7612)
        data = requests([(0, k, seq, 0) for k in range(12) for seq in ((0, 0), (0, 1), (1, 0), (1, 1))])
        direct, n = execute(model, data, self.tape, trace=True)
        trace = []
        observed, m = execute(model, data, self.tape, trace=True, attention=trace)
        self.assertTrue(torch.equal(direct, observed))
        self.assertEqual(m, n)
        with self.assertRaises(ValueError):
            execute(model, data, self.tape, trace=True, attention=trace)
        obs = AttentionCounts()
        obs.record(data, trace, observed)
        self.assertEqual(obs.summary()["BA/1"]["reached"], 12)
        self.assertEqual(sum(r["reached"] for r in obs.summary().values()), int(observed[:, :, 0].sum()))
        first = evaluate(model, self.tape, self.episodes, "binary")
        second = evaluate(model, self.tape, self.episodes, "binary", observer=AttentionCounts())
        require_equal(first, second)

    def test_unseen_excluded(self):
        model, _ = fresh_policy(7613)
        for ops in ((1, 0), (1, 2), (1, 1, 0)):
            batch = requests([(0, k, ops, 0) for k in range(8)])
            before = self.tape.lookups
            with self.assertRaises(ValueError):
                SlotObjective(0)(model, batch, self.tape, 0)
            self.assertEqual(before, self.tape.lookups)

    def test_no_hint_is_action_only(self):
        p, _ = fresh_policy(7612)
        q, _ = fresh_policy(7612)
        batch = self.data.slice(0, 8)
        ordinary, n = execute(p, batch, self.tape, train=True)
        actual, m = SlotObjective(9216)(q, batch, self.tape, 9216)
        self.assertEqual(n, m)
        self.assertTrue(torch.equal(ordinary, actual))
        ordinary.backward()
        actual.backward()
        for one, two in zip(p.parameters(), q.parameters(), strict=True):
            self.assertTrue(torch.equal(one.grad, two.grad))

    def test_training_loss_and_replay(self):
        p, opt = fresh_policy(7612)
        initial = identity(p)
        objective = SlotObjective(0)
        summary = learn(p, opt, self.data, self.tape, 0, 256, objective=objective)
        objective.finish(summary)
        self.assertLess(summary["selector"]["action_ce"], summary["loss"])
        self.assertNotEqual(initial, identity(p))
        with TemporaryDirectory() as d:
            meta = dict(seed=7612, lessons=self.order, reader=self.initial)
            path = Path(d)/"snapshot.pt"
            pin = save(path, p, opt, meta, 256, summary)
            learn(p, opt, self.data, self.tape, 256, 258, objective=SlotObjective(256))
            state = torch.get_rng_state()
            q, opt2, _ = restore(path, pin, meta, 256)
            learn(q, opt2, self.data, self.tape, 256, 258, objective=SlotObjective(256))
            self.assertEqual(identity(q), identity(p))
            self.assertTrue(full_match(opt2.state_dict(), opt.state_dict()))
            self.assertTrue(torch.equal(state, torch.get_rng_state()))
            with self.assertRaises(ValueError):
                restore(path, pin, dict(meta, lessons="x"), 256)

    def test_screen_zero(self):
        policy, opt = fresh_policy(7612)
        panels = {s: (self.episodes, self.tape) for s in SPLITS}
        base = control(7612, "binary", "a"*64, self.order, panels, identity(policy))
        record = identify(base)
        with TemporaryDirectory() as d:
            data = child(policy, opt, record, self.data, panels, 0, Path(d), lambda: None)
            self.assertEqual(data["cursor"], 0)
            self.assertEqual(data["identity"], record)
            self.assertEqual(identity(policy), data["model"])
