import unittest

import torch

from sss.suites.ascii_school.reader_compose import tables, training
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode, loss, update
from .structured_delayed import optimizer
from .structured_teaching import Learner, objective


class Internal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = tables()

    def test_one_call_equivalence(self):
        x, op, y, loc, match = encode(training(self.tables, True)[:8], "cpu")
        self.assertIsNone(op)
        for packet in (False, True):
            net = Composer(packet, 32, 64, 4, 4)
            original = Learner(packet, 32, 64, 4, 4)
            original.load_state_dict(net.state_dict())
            for previous in (None, y[:, 0]):
                a = net(x, op, previous)
                b = original(x, previous)
                self.assertTrue(full_match(a, b))
            self.assertTrue(full_match(loss(a, y, loc, match, "correct")[:3],
                                      objective(b, y, loc[:, 0], match[:, 0], True)))

    def test_hint_isolation_and_shift(self):
        examples = training(self.tables)[::59][:8]
        data = encode(examples, "cpu")
        x, op, y, loc, match = data
        self.assertEqual(loc.tolist(), [list(r.trace()) for r in examples])
        for packet in (True, False):
            net = Composer(packet, 32, 64, 4, 4)
            outputs = net(x, op, y[:, 0])
            shifted = loss(outputs, y, loc, match, "shuffled")
            check = loss(outputs, y, loc.roll(1, 0), match.roll(1, 0), "correct")
            self.assertTrue(full_match(shifted[:3], check[:3]))
            self.assertTrue(torch.equal(shifted[1], loss(outputs, y, loc, match, "off")[0]))
            for condition in ("off", "shuffled", "correct"):
                metrics = update(net, optimizer(net), data, condition)
                self.assertTrue(torch.isfinite(metrics).all())

    def test_census_without_optimization(self):
        from .dnpa_probe import identity
        from .reader_compose_eval import evaluate, prepare

        for single in (False, True):
            data = {k: v[:2] for k, v in self.tables.items()}
            prepared = prepare(data, single)
            for packet in (True, False):
                net = Composer(packet, 32, 64, 4, 4)
                before = identity(net)
                results = evaluate(net, prepared, "cpu")
                self.assertEqual(before, identity(net))
                for split, block in results.items():
                    self.assertEqual(block["calls"], 96 if single else 192)
                    self.assertEqual("order" in block, not single)
                    expected = {"familiar": 48} if single else {"familiar": 72, "omitted": 24}
                    for name, count in expected.items():
                        cell = block["cells"][name]
                        self.assertEqual(cell["controls"]["solver"]["strict"], count)
                        self.assertEqual(cell["controls"]["blind"]["strict"], 0)
                        self.assertEqual(cell["controls"]["constant"]["strict"], 0)
                        self.assertEqual(len(cell["groups"]), count)
                        self.assertEqual(sum(cell["groups"]), cell["stages"][-1]["strict"])

    def test_split_runner(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from .reader_compose_run import run

        starts = set()
        with TemporaryDirectory() as d:
            for cell in ("sequence_single", "packet_shuffled"):
                report = run(Path(d)/cell, cell, "cpu", mini=True)
                design = report["design"]
                starts.add(design["initial"])
                self.assertEqual(report["rows"][-1]["model"], design["restart"]["model"])
                self.assertEqual(design["tokens"], 1600)
                self.assertEqual(len(report["rows"][-1]["interval"]), 5)
        self.assertEqual(len(starts), 1)
