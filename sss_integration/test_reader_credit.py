from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_compose import tables, training
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode, update as ordinary
from .reader_credit import SIGNALS, ordered, run, stream_checkpoint, terms, update
from .structured_delayed import optimizer


class Credit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bank = training(tables(), True)
        cls.data = encode([bank[k] for k in ordered()[:8]], "cpu")

    def test_shift_targets_and_route_gradient(self):
        x, _, y, support, _ = self.data
        for packet in (False, True):
            net = Composer(packet, 32, 64, 4, 8)
            stages = net(x, None, y[:, 0])
            values = terms(stages, y, support)
            self.assertEqual(tuple(values), SIGNALS[1:])
            moved = terms(stages, y.roll(1, 0), support.roll(1, 0))
            for k in ("early", "later", "route"):
                self.assertTrue(torch.equal(values[k+"_shift"], moved[k]))
                grad, = torch.autograd.grad(values[k], net.layers[0].qkv.weight, retain_graph=True)
                self.assertTrue(torch.isfinite(grad).all() and grad.abs().sum() > 0)
            self.assertIsNone(torch.autograd.grad(values["route"], net.layers[4].qkv.weight,
                                                  allow_unused=True)[0])

    def test_baseline_equivalence(self):
        for packet in (False, True):
            net = Composer(packet, 32, 64, 4, 8)
            clone = deepcopy(net)
            a, b = optimizer(net), optimizer(clone)
            ordinary(net, a, self.data, "correct")
            self.assertEqual(update(clone, b, self.data, "baseline").shape, (11,))
            self.assertEqual(identity(net), identity(clone))
            self.assertTrue(full_match(a.state_dict(), b.state_dict()))

    def test_cursor(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"packet_route"
            result = run(path, "packet_route", "cpu", mini=True)
            state = torch.load(path/"endpoint.pt", weights_only=True)
            self.assertEqual(state["model"], result["design"]["restart"]["model"])
            self.assertEqual(state["cursor"], 2)
            self.assertTrue(all(int(v["step"]) == 2 for v in state["opt"]["state"].values()))
            out = BytesIO()
            other = Path(d)/"second"
            receipt = run(other, "packet_route", "cpu", mini=True, stream=out)
            self.assertFalse((other/"endpoint.pt").exists())
            self.assertEqual(sha256(out.getvalue()).hexdigest(), receipt["sha256"])
            out.seek(0)
            replay = torch.load(out, weights_only=True)
            for key in ("net", "opt", "cpu", "gpu", "cursor", "design", "model"):
                self.assertTrue(full_match(state[key], replay[key]))

    def test_short_stream(self):
        class Broken(BytesIO):
            def write(self, data):
                return len(data)-1

        with self.assertRaisesRegex(OSError, "Short"):
            stream_checkpoint(dict(model=torch.zeros(2)), Broken())
