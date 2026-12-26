from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_depth import CELLS, SEEDS, SIGNALS, rotation, schedule
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode
from .reader_credit import update as screen
from .reader_depth import costs, run, update
from .structured_delayed import optimizer


class Depth(unittest.TestCase):
    def test_targets(self):
        z = torch.randn(8, 32, requires_grad=True)
        y = torch.arange(14, 22)
        drawn = 39-y
        values = costs(z, y, drawn)
        self.assertEqual(tuple(values), SIGNALS[1:])
        uniform = torch.zeros_like(z)
        uniform[:, 14:26] = 1/12
        target = F.one_hot(y, 32).float()
        expected = dict(correct=target, shift=target.roll(1, 0), uniform=uniform,
                        random=F.one_hot(drawn, 32).float(), smooth=.9*target+.1*uniform)
        for name, probability in expected.items():
            grad, = torch.autograd.grad(values[name], z, retain_graph=True)
            self.assertTrue(torch.allclose(grad, (z.softmax(-1)-probability)/8, atol=1.e-7))
        self.assertEqual(values["uniform"], costs(z, drawn, y)["uniform"])

    def test_replay(self):
        with TemporaryDirectory() as d:
            stream = BytesIO()
            result = run(Path(d)/"test", "packet_random", 7613, "cpu", True, stream)
            stream.seek(0)
            state = torch.load(stream, weights_only=True)
            self.assertEqual(state["model"], result["design"]["restart"]["model"])
            self.assertEqual(state["design"]["draws"], digest(schedule(7613)[1][:16]))
            self.assertEqual(sum(result["rows"][1]["interval"][-12:]), 1.)

    def test_pairing(self):
        for seed in SEEDS:
            self.assertEqual(set(rotation(seed)), set(CELLS))
            self.assertEqual(rotation(seed)[0], CELLS[2*SEEDS.index(seed)])
            ids, draws = schedule(seed)
            self.assertEqual(len(ids), 8*4608)
            self.assertEqual(set(draws), set(range(14, 26)))
            self.assertEqual(schedule(seed), (ids, draws))
        cases = training(tables(), True)
        batch = encode([cases[i] for i in ids[:8]], "cpu")
        for signal, previous in (("baseline", "baseline"), ("shift", "later_shift"), ("correct", "later")):
            a = Composer(True, 32, 64, 4, 8)
            b = deepcopy(a)
            left, right = optimizer(a), optimizer(b)
            screen(a, left, batch, previous)
            update(b, right, (*batch, torch.tensor(draws[:8])), signal)
            self.assertTrue(full_match(a.state_dict(), b.state_dict()))
            self.assertTrue(full_match(left.state_dict(), right.state_dict()))
