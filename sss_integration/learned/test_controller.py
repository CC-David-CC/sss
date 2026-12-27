from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import bank, solve_path
from sss.suites.ascii_school.learned.grading import grade, groups, judge
from ..dnpa_probe import identity
from ..dnpa_regularization import full_match
from ..reader_substeps import initialized
from .controller import Census, execute, fresh_policy, learn, lesson, requests
from .online import Live, census, register
from .saves import restore, save


class TinyController(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.use_deterministic_algorithms(True)
        cls.net, _ = initialized(7612, True, "cpu", True)
        cls.net.eval().requires_grad_(False)
        cls.before = identity(cls.net)
        cls.cases = bank("practice")[:2]
        cls.reader, cls.receipt = census(cls.net, cls.cases)

    def tearDown(self):
        self.assertEqual(identity(self.net), self.before)
        self.assertTrue(all(p.grad is None for p in self.net.parameters()))

    def test_onehot(self):
        keys = torch.arange(12)
        logits = torch.randn(12, 32)
        for edit in ("shift", "zero", "unchanged"):
            v, *_ = register(self.net, keys, logits, "token", edit)
            z, *_ = register(self.net, keys, logits, "onehot", edit)
            self.assertTrue(torch.equal(v, z))
        with self.assertRaises(ValueError):
            register(self.net, torch.tensor([15]), logits[:1], "latent")
        # Exercise the stop path even when the random reader makes no valid first call.
        req = requests([(0, k, (0, 1), 0) for k in range(12)])
        ids, zero = torch.arange(12), torch.zeros(12, dtype=torch.long)
        one = zero+1
        plain, _ = Live(self.net, self.cases)(req, ids, zero, one, keys, one, None)
        for mode in ("token", "onehot", "latent"):
            scores = torch.full((12, 32), -2000.).scatter_(1, keys[:, None], 1.)
            v, *_ = register(self.net, keys, scores, mode)
            output, _ = Live(self.net, self.cases, mode)(req, ids, zero, one, keys.roll(2), one, (v, one))
            self.assertTrue(torch.equal(output, plain))
        self.assertEqual(len(self.net.token._forward_hooks), 0)

    def test_restart(self):
        tape = self.reader.tokens.repeat(32, 1, 1, 1, 1, 1, 1)
        reader = Census(tape)
        # Tiny procedural fixture. Do not report this random network's scores.
        data, pin = lesson(7612, "balanced", 12)
        meta = dict(seed=7612, lessons=pin, reader=self.before)
        p, opt = fresh_policy(7612)
        print("policy", identity(p), sum(x.numel() for x in p.parameters()))
        learn(p, opt, data, reader, 0, 3)
        small = data.slice(0, 8)
        out, _ = execute(p, small, reader, trace=True)
        with TemporaryDirectory() as d:
            path = Path(d)/"step-3.pt"
            key = save(path, p, opt, meta, 3, out.tolist())
            with self.assertRaises(ValueError):
                restore(path, key, dict(meta, seed=7614), 3)
            learn(p, opt, data, reader, 3, 12)
            rng = torch.get_rng_state()
            expected, _ = execute(p, small, reader, trace=True)
            q, other, stamp = restore(path, key, meta, 3)
            actual, _ = execute(q, small, reader, trace=True)
            self.assertEqual(digest(actual.tolist()), stamp)
            learn(q, other, data, reader, 3, 12)
            self.assertTrue(torch.equal(torch.get_rng_state(), rng))
            self.assertTrue(full_match(opt.state_dict(), other.state_dict()))
            self.assertEqual(identity(p), identity(q))
            for _ in range(2):
                test, _ = execute(q, small, reader, trace=True)
                self.assertTrue(torch.equal(test, expected))

    def test_free_calls(self):
        req = requests([(t, k, (i, j), k % 2) for t in range(2) for i in range(4)
                        for j in range(4) for k in range(12)])
        baseline, count = execute(None, req, self.reader, trace=True)
        live = Live(self.net, self.cases)
        online, ran = execute(None, req, live, trace=True)
        self.assertTrue(torch.equal(online, baseline))
        self.assertEqual(live.calls, count)
        self.assertEqual(count, ran)

    def test_hard_failures(self):
        case = self.cases[0]
        a, b = solve_path(case, 0, (1, 0))
        good = [[1, 0, 1, 0, 0, 0, a, 27, 1, 1], [1, 0, 0, 1, 1, a, b+14, 27, 1, 1]]
        self.assertTrue(judge(case, 0, (1, 0), good)["path"])
        for i, val in ((2, 0), (3, 1), (4, 1), (6, (a+1) % 12), (7, 28), (8, 0), (9, 0)):
            bad = [r.copy() for r in good]
            bad[0][i] = val
            self.assertFalse(judge(case, 0, (1, 0), bad)["path"])
        panels = list(groups(self.cases))[:6]
        req = requests([r for _, group in panels for r in group])
        trace, calls = execute(None, req, self.reader, trace=True)
        summary, _, _ = grade(self.cases, panels, trace.tolist(), "balanced")
        self.assertEqual(summary["all"]["calls"], calls)
