from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_ordered import CELLS, FOLDS, SIGNALS, order, rotation
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode, update as original
from .reader_compose_eval import dependency, prepare
from .reader_ordered import TARGETS, costs, run, update
from .structured_delayed import optimizer


class Ordered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tables()
        requests = training(cls.data)
        cls.batch = encode([requests[i] for i in order(7613)[:8]], "cpu")

    def test_folds(self):
        for seed in SEEDS:
            self.assertEqual(set(rotation(seed)[:8]), set(CELLS[:8]))
            self.assertEqual(set(rotation(seed)[8:]), set(CELLS[8:]))
            self.assertEqual(len(order(seed)), 18432)
        for fold in FOLDS.values():
            practice = training(self.data, False, fold)
            self.assertEqual(len(practice), 2304)
            self.assertFalse(any(r.ops == fold for r in practice))
            panel = prepare({"practice": self.data["practice"][:2]}, False, fold)["practice"]
            (x, op, *_), groups, *_ = panel
            idx = groups["omitted"][1][:, 0]
            self.assertEqual(len(idx), 24)
            self.assertTrue((x[idx, 1] == 12+fold[0]).all() and (op[idx] == 12+fold[1]).all())

    def test_first_miss(self):
        loc = torch.tensor([[0, 2], [2, 2], [1, 0]])
        selected = torch.tensor([[1, 0, 2, 2], [0, 0, 1, 1], [1, 1, 1, 2]])
        y = torch.tensor([[1, 27], [5, 27], [6, 27]])
        output = y[:, None].repeat(1, 4, 1)
        output[0, -1, 1] = 0
        result = dict(outputs=output, helper=selected, route=torch.nn.functional.one_hot(selected, 3).float())
        record = dependency(result, y, loc, torch.arange(3))
        self.assertEqual(record["helper"], record["native"])
        self.assertEqual(record["native"], dict(first_miss=dict(n=1, exact=1),
                                                second_miss=dict(n=1, exact=1), both=dict(n=1, exact=0)))

    def test_controls_and_gradient(self):
        self.assertEqual(set(TARGETS), set(SIGNALS))
        x, op, y, loc, _ = self.batch
        for packet in (False, True):
            net = Composer(packet, 32, 64, 4, 8)
            stages = net(x, op, y[:, 0])
            raw = costs(stages, loc)
            moved = costs(stages, loc.roll(1, 0))
            swapped = costs(stages, loc.flip(1))
            self.assertTrue(full_match(moved[:2], raw[2:4]))
            self.assertTrue(full_match(swapped[:2], raw[4:]))
            first, = torch.autograd.grad(raw[0], net.layers[4].qkv.weight, allow_unused=True, retain_graph=True)
            second, = torch.autograd.grad(raw[1], net.layers[4].qkv.weight)
            self.assertIsNone(first)
            self.assertGreater(float(second.abs().sum()), 0.)
            for signal, control in (("answer", "off"), ("trace", "correct")):
                a, b = deepcopy(net), deepcopy(net)
                left, right = optimizer(a), optimizer(b)
                update(a, left, self.batch, signal)
                original(b, right, self.batch, control)
                self.assertTrue(full_match(a.state_dict(), b.state_dict()))
                self.assertTrue(full_match(left.state_dict(), right.state_dict()))

    def test_replay(self):
        with TemporaryDirectory() as d:
            f = BytesIO()
            record = run(Path(d)/"both", "sequence_both", 7612, "AA", "cpu", True, f)
            f.seek(0)
            state = torch.load(f, weights_only=True)
            self.assertEqual(state["design"]["omitted"], [0, 0])
            self.assertEqual(state["model"], record["design"]["restart"]["model"])
            end = record["rows"][-1]
            self.assertEqual(len(end["interval"]), len(state["design"]["metrics"]))
            for v in end["scores"]["validation"]["cells"].values():
                for counts in v["dependency"].values():
                    self.assertEqual(sum(c["exact"] for c in counts.values()), v["stages"][-1]["exact"])
                    self.assertEqual(sum(c["n"] for c in counts.values()), len(v["groups"]))

    def test_reduced_panel(self):
        from tools.residual.reader_compose import reduce
        from tools.residual.reader_ordered import MEASURES, census, check_panel

        with TemporaryDirectory() as d:
            path = Path(d)
            run(path/"packet_first", "packet_first", 7612, "BA", "cpu", True)
            r = reduce(path, "packet_first")
            self.assertEqual(r["design"]["metrics"], MEASURES)
            dims = census({k: items[:2] for k, items in self.data.items()}, "BA")
            a, b = r["rows"]
            for split in dims:
                check_panel(a["scores"][split], dims[split], None)
                check_panel(b["scores"][split], dims[split], a["scores"][split])
