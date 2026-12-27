"""CPU-only proofs for the timed, instrumented replay."""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from . import reader_substeps_compare as trainer
from . import reader_substeps_zoom as zoom
from .dnpa_regularization import full_match
from .reader_ba_long import unpack
from .reader_substeps import run as value
from .reader_substeps_fields import run as fields


class Timing(unittest.TestCase):
    def test_matched_and_changed_answers(self):
        former = torch.tensor([True, False, True, False])
        latter = torch.tensor([True, True, False, False])
        self.assertEqual(zoom.outcome(latter, former), dict(now=2, gained=1, kept=1, lost=1))
        self.assertEqual(zoom.outcome(latter, None), dict(now=2))
        with self.assertRaises(ValueError):
            zoom.outcome(latter, former[:2])

    def test_original_clock_and_predictions(self):
        row = dict(step=64512, model="a", scores={"familiar": [1, 0]}, interval={"C": [1, 2]})
        zoom.match_row(dict(row, elapsed=1), dict(row, elapsed=2))
        for k, v in (("model", "b"), ("step", 64513), ("scores", {"familiar": [0, 1]}),
                     ("interval", {"C": [2, 1]})):
            with self.subTest(key=k), self.assertRaisesRegex(ValueError, "mismatch"):
                zoom.match_row(row, {**row, k: v})

    def test_manifest(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            with self.assertRaisesRegex(ValueError, "Missing"):
                zoom.manifest(root, zoom.START)
            (root/"run.json").write_text("{}")
            for i in range(52224, 73729, 3072):
                (root/f"step-{i}.json.gz").write_text(str(i))
            first = zoom.manifest(root, zoom.START)
            with self.assertRaisesRegex(ValueError, "Different historical"):
                zoom.historical(7612, root, root)
            step = root/"step-58368.json.gz"
            step.write_text("changed")
            self.assertNotEqual(first, zoom.manifest(root, zoom.START))
            step.unlink()
            step.symlink_to(root/"run.json")
            with self.assertRaisesRegex(ValueError, "Missing"):
                zoom.manifest(root, zoom.START)

    def test_solver_and_wrong_route(self):
        panel = trainer.prepare_tests({"fresh": trainer.panels()["fresh"][:2]})[1]["fresh"]
        _, _, labels, loc, _ = panel[0]
        logits = torch.zeros(len(labels), 256)
        got, masks = zoom.score(panel, (labels, logits, loc), {}, None)
        self.assertEqual(got["familiar"]["strict"]["now"], 72)
        self.assertEqual(got["omitted"]["strict"]["now"], 24)
        wrong = loc.clone()
        wrong[:, 1] = (wrong[:, 1]+1) % 24
        new, _ = zoom.score(panel, (labels, logits, wrong), masks, None)
        part = new["omitted"]
        self.assertEqual((part["first"], part["second"], part["linked_exact"]), (24, 0, 0))
        self.assertEqual(part["linked"]["lost"], 24)
        self.assertEqual(part["strict"]["kept"], 24)
        no_stop = labels.clone()
        no_stop[:, 1] = labels[:, 0]
        miss, _ = zoom.score(panel, (no_stop, logits, loc), masks, None)
        self.assertEqual(miss["familiar"]["symbol"], 72)
        self.assertEqual(miss["familiar"]["exact"]["now"], 0)
        self.assertEqual(miss["familiar"]["strict"]["lost"], 72)

    def test_split_instructions(self):
        panel = trainer.prepare_tests({"fresh": trainer.panels()["fresh"][:2]})[1]["fresh"]
        x, op, y, loc, _ = panel[0]
        logits = torch.zeros(len(y), 256)
        correct = y, logits, loc
        _, masks = zoom.score(panel, correct, {}, None)
        result, state = zoom.split_orders(panel, correct, masks, {})
        for row in result.values():
            self.assertEqual(row["same"]["now"], 24)
        altered = y.clone()
        altered[(x[:, 1] == 13) & (op == 12), 1] = 0
        predictions = altered, logits, loc
        _, update = zoom.score(panel, predictions, masks, None)
        result, _ = zoom.split_orders(panel, predictions, update, state)
        self.assertEqual(result["BA"]["same"]["lost"], 24)
        self.assertEqual(result["AB"]["strict"]["kept"], 24)
        for code in ("AA", "BB"):
            self.assertEqual(result[code]["same"]["kept"], 24)
            self.assertEqual(result[code]["strict"]["lost"], 24)
        x[0, 1] = 13
        with self.assertRaises(ValueError):
            zoom.split_orders(panel, correct, masks, {})

    def test_training_identity(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            seed = 7612
            sink = BytesIO()
            a = value(root/"v", seed, "packet", sink, "cpu", mini=True)
            data = sink.getvalue()
            sink = BytesIO()
            parent = fields(root/"f", a, seed, "packet", a["sha256"], len(data),
                            BytesIO(data*2), sink, "cpu", mini=True)
            for end in (36864, 49152, 61440, 73728):
                data = sink.getvalue()
                sink = BytesIO()
                incoming = parent, parent["sha256"], len(data), BytesIO(data*2)
                actual = trainer.run(root/str(end), seed, "packet", "staged", end, sink, "cpu",
                                     incoming=incoming, mini=True, extension=end > 49152)
                if end < 73728:
                    parent = actual
            functions = trainer.prepare_tests, trainer.advance, trainer.write_row
            expected = unpack(sink.getvalue(), actual["sha256"], actual)
            replay = BytesIO()
            orders = []
            out = zoom.replay(root/"trace", parent, actual, len(data), BytesIO(data*2), replay,
                              mini=True, orders=orders)
            self.assertEqual([r["step"] for r in orders], [r["step"] for r in out["readings"]])
            for record, reading in zip(orders, out["readings"], strict=True):
                for name in ("practice", "fresh"):
                    for k in ("exact", "strict", "linked"):
                        total = sum(record[name][code][k]["now"] for code in ("AA", "AB", "BB"))
                        self.assertEqual(total, reading[name]["familiar"][k]["now"])
                        self.assertEqual(record[name]["BA"][k], reading[name]["omitted"][k])
            self.assertEqual(len(out["readings"]), 5)
            self.assertEqual(out["checked"], actual["design"]["steps"])
            observed = trainer.read_report(root/"trace")
            state = unpack(replay.getvalue(), observed["sha256"], observed)
            for name in ("net", "opt", "cpu", "gpu", "cursor", "design"):
                self.assertTrue(full_match(expected[name], state[name]), name)
            corrupt = deepcopy(actual)
            corrupt["rows"][-1]["interval"]["C"]["count"] -= 1
            with self.assertRaisesRegex(ValueError, "interval mismatch"):
                zoom.replay(root/"wrong", parent, corrupt, len(data), BytesIO(data*2), BytesIO(), mini=True)
            self.assertEqual(functions, (trainer.prepare_tests, trainer.advance, trainer.write_row))
