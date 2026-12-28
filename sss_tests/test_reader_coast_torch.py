"""Independent AdamW arithmetic and small, practice-only model tests."""

from copy import deepcopy
from importlib.util import find_spec
from math import sqrt
import unittest

from sss.suites.ascii_school.reader_coast import ARMS, optimizer_step
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import panels


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class AdamControls(unittest.TestCase):
    def setUp(self):
        import torch
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)

    def test_three_steps_against_scalar_equations(self):
        import torch
        from sss_integration.reader_coast_step import Policy
        from sss_integration.structured_delayed import optimizer
        for name in ARMS:
            net = torch.nn.Linear(1, 1, bias=False).double()
            opt = optimizer(net)
            w = net.weight
            with torch.no_grad():
                w.fill_(1.5)
            opt.state[w] = dict(step=torch.tensor(18.), exp_avg=torch.full_like(w, -.2),
                                exp_avg_sq=torch.full_like(w, .31))
            policy = Policy(net, opt, name)
            x = 1.5
            m = 0. if name in ("no_first", "decay", "reset") else -.2
            v = 0. if name in ("decay", "reset") else .31
            for i, g in enumerate((.8, -.3, .5), 1):
                w.grad = torch.full_like(w, g)
                policy.step()
                t = optimizer_step(name, i, 18)
                if name != "frozen":
                    if name in ("decay", "coast"):
                        g = 0.
                    m = .9*m + .1*g
                    v = .95*v + .05*g*g
                    x *= 1-.0003*.01
                    x -= .0003*(m/(1-.9**t))/(sqrt(v/(1-.95**t))+1.e-8)
                with self.subTest(arm=name, step=i):
                    self.assertAlmostEqual(float(w.detach()), x, places=13)
                    self.assertAlmostEqual(float(opt.state[w]["exp_avg"]), m, places=13)
                    self.assertAlmostEqual(float(opt.state[w]["exp_avg_sq"]), v, places=13)
                    self.assertEqual(int(opt.state[w]["step"]), t)
                    self.assertEqual(float(w.grad), g)

    def test_reject_missing_before_zeroing_or_stepping(self):
        import torch
        from sss_integration.reader_coast_step import Policy
        from sss_integration.structured_delayed import optimizer
        net = torch.nn.Linear(1, 1)
        opt = optimizer(net)
        for p in net.parameters():
            p.grad = torch.ones_like(p)
        opt.step()
        for name in ARMS:
            opt.zero_grad(set_to_none=True)
            net.weight.grad = torch.ones_like(net.weight)
            before = net.weight.detach().clone()
            with self.assertRaisesRegex(ValueError, "Missing active"):
                Policy(net, opt, name).step()
            self.assertEqual(float(net.weight.grad), 1.)
            self.assertTrue(torch.equal(before, net.weight))
        with self.assertRaises(ValueError):
            Policy(net, opt, "invalid")

    def test_float32_shrinkage_and_tied_weights(self):
        import torch
        from sss_integration.reader_coast_step import distance
        net = torch.nn.Linear(2, 1, bias=False)
        net.alias = net.weight
        with torch.no_grad():
            net.weight.copy_(torch.tensor([[3., 4.]]))
            parent = dict(net=deepcopy(net.state_dict()))
            for _ in range(128):
                net.weight.mul_(1.-.0003*.01)
        norm, change = distance(net, parent, decay_steps=128)
        self.assertEqual(norm, 5.)
        self.assertAlmostEqual(change/5, 1-(1-.000003)**128, delta=1.e-5)
        with self.assertRaisesRegex(ValueError, "decay-only"):
            distance(net, parent, decay_steps=127)
        self.assertEqual(parent["net"]["weight"].tolist(), [[3., 4.]])

    def test_practice_replay_and_rollback(self):
        import torch
        from sss_integration.reader_coast import (
            answer_split, check_state, encode, event_records, familiar, fork, initialized, observe,
            prepare_sample, restore, take,
        )
        from sss_integration.reader_ordered import update
        from sss_integration.structured_horizon import snapshot
        data = {"practice": panels()["practice"][:4]}
        bank = encode(training(data), "cpu")
        sample = {s: (q, familiar(q[-1])) for s, q in prepare_sample(data).items()}
        net, opt = initialized(7612, True, "cpu", True)
        ids = torch.arange(8, 32).view(3, 8)
        update(net, opt, take(bank, torch.arange(8)), "both")
        parent = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 1}]}, "cpu"))
        batches = [take(bank, i) for i in ids]
        proof = answer_split(net, opt, batches[:2], "cpu", parent)
        offsets = (0, 1, 3)
        rows, events, previous = [], [], {}
        for k in range(4):
            if k:
                events.append(update(net, opt, batches[k-1], "answer"))
            if k in offsets:
                row, previous, _ = observe(net, opt, sample, "cpu", previous)
                rows.append(dict(**row, step=1+k, offset=k))
        end = deepcopy(snapshot(net, opt, {}, {"rows": [{"step": 4}]}, "cpu"))
        anchor = dict(rows=rows, updates=event_records(events))

        def run(name, indices=ids, split=proof):
            return fork(net, opt, parent, bank, indices, sample, "cpu", name, split,
                        anchor, offsets=offsets)

        ends = set()
        for name in ARMS:
            arm, flags, norm = run(name)
            self.assertEqual(tuple(flags), offsets)
            self.assertGreater(norm, 0.)
            self.assertEqual([r["opt_step"] for r in arm["rows"]],
                             [optimizer_step(name, k, 1) for k in offsets])
            for row in arm["rows"]:
                self.assertEqual(row["relative"], row["displacement"]/norm)
                self.assertEqual(row["displacement"] == 0, not row["offset"] or name == "frozen")
            ends.add(arm["rows"][-1]["model"])
            if name == "answer":
                check_state(net, opt, "cpu", end)
            if name == "frozen":
                check_state(net, opt, "cpu", parent)
        self.assertEqual(len(ends), len(ARMS))
        with self.assertRaisesRegex(ValueError, "answer reading"):
            run("answer", ids.flip(0))
        with self.assertRaisesRegex(ValueError, "answer split"):
            run("answer", split=dict(proof, model="bad"))
        restore(net, opt, parent, "cpu")
        check_state(net, opt, "cpu", parent)
