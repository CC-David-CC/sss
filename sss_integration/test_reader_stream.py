import unittest

import torch

from sss.suites.ascii_school.reader_stream import episode, generate_tables, START
from .reader_cache import locate, prepare
from .reader_stream import ARMS, SPARSE, batch, evaluate, grade, online, switch
from .structured_teaching import Learner


class Online(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.manual_seed(7694)
        cls.net = Learner(True, 32, 64, 4, 8).eval()
        cls.ep = episode(generate_tables(set())[0], START)
        data = batch([e for step in cls.ep for e in step], "cpu")
        cls.x = data[0].view(17, 8, 99)
        cls.truth = data[1].view(1, 17, 2, 2, 2, 2)

    @torch.inference_mode()
    def test_independent_writes_and_bounded_work(self):
        cache = prepare(self.net, self.x[0])[0]
        prev = locate(self.net, self.x[0])
        initial = cache.clone()
        sizes = []
        hooks = [b.qkv.register_forward_hook(lambda m, a, y: sizes.append(y.shape[:2])) for b in self.net.layers]
        try:
            new, _, _, out, _ = switch(self.net, dict.fromkeys(SPARSE, cache), prev, self.x[1])
        finally:
            for h in hooks:
                h.remove()
        self.assertEqual(sizes, [(8, 99)]*2+([(16, 6)]*8+[(8, 1)]*16)*6)
        self.assertTrue(torch.equal(cache, initial))
        self.assertTrue(torch.equal(new["pair"], new["clean"]))
        self.assertTrue(torch.equal(out["pair"][0], out["clean"][0]))
        self.assertEqual(len({v.data_ptr() for v in new.values()}), len(SPARSE))
        self.assertFalse(torch.equal(new["pair"], new["shift"]))
        bad = self.x.clone()
        bad[6, 1, 4] += 1
        with self.assertRaises(ValueError):
            online(self.net, bad)

    def test_oracle_and_one_wrong_view(self):
        truth = self.truth
        out = truth[:, 1:].clone()
        raw = torch.nn.functional.one_hot(out[..., 0], 32).float()
        row, flags = grade(truth[:, 0], out, raw, truth, out)
        self.assertEqual(flags.tolist(), [True])
        self.assertEqual(row["answers"], 128)
        self.assertEqual(row["blocks"], [1]*4)
        for k, n in dict(key=16, relation=16, payload=64, order=64, history=32, adjacent=128).items():
            self.assertEqual(row["edits"][k], dict(n=n, both=n, flips=0 if k in ("order", "history") else n))
        out[0, -1, 0, 0, 0, 1] = 0
        row, flags = grade(truth[:, 0], out, raw, truth, truth[:, 1:])
        self.assertEqual(flags.tolist(), [False])
        self.assertEqual(row["transitions"][-1], dict(retained=0, gained=0, lost=1))
        self.assertEqual(row["edits"]["history"]["flips"], 1)
        self.assertEqual(row["disagreed"], [0]*15+[1])

    def test_full_run(self):
        result = evaluate(self.net, [self.ep])
        self.assertEqual(result["controls"]["scan"], 1)
        self.assertEqual(result["controls"]["previous"], 0)
        self.assertEqual(result["agreement"]["changed"], 0)
        self.assertEqual(result["agreement"]["outside"], 0)
        self.assertEqual(tuple(result["scores"]), ARMS)
        self.assertEqual(result["scores"]["full"]["disagreed"], [0]*16)
        self.assertEqual(result["drift"]["pair"][0], result["drift"]["clean"][0])
        self.assertEqual(result["scores"]["full"]["edits"]["history"]["flips"], 0)

    @torch.inference_mode()
    def test_no_future_or_cross_lane_inputs(self):
        # Alter a whole lane, then change only a later request in every lane.
        first = online(self.net, self.x)
        x = self.x.clone()
        x[:, 0] = x[:, 5]
        x[13:15] = x[13:15].flip(0)
        second = online(self.net, x)
        for j in range(12):
            for name in ARMS:
                for a, b in zip(first[1][j][name], second[1][j][name], strict=True):
                    self.assertTrue(torch.equal(a[1:], b[1:]))
        for j in (14, 15):
            # Once current and prior requests match, the clean reference agrees too.
            for name in ("full", "clean") if j == 15 else ("full",):
                self.assertTrue(torch.equal(first[1][j][name][1][1:], second[1][j][name][1][1:]))
