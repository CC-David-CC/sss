import json
from pathlib import Path
import tempfile
import unittest

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.reader_transfer import VARIANTS, panel
from .dnpa_probe import identity
from .reader_transfer import evaluate, run, score
from .structured_teaching import Learner, batch


class ReaderTests(unittest.TestCase):
    def test_scores(self):
        groups = panel("validation")[:16]
        _, y, *_ = batch([g[k] for g in groups for k in VARIANTS], "cpu")
        y = y.view(len(groups), -1, 2)
        oracle, _ = score(y, y)
        self.assertEqual(oracle["strict"], len(groups))
        alt = y.clone()
        alt[:, -1, 1] = 0
        bad, _ = score(y, alt)
        self.assertEqual((bad["exact"], bad["strict"]), (len(groups), 0))
        self.assertEqual(bad["edits"]["ids"]["flips"], len(groups))

    def test_neural_controls(self):
        groups = panel("validation", True)[:16]
        for packet in (True, False):
            net = Learner(packet, 32, 64, 4, 4)
            before = identity(net)
            row = evaluate(net, groups, "cpu")
            self.assertEqual(before, identity(net))
            self.assertFalse(any(p.grad is not None for p in net.parameters()))
            self.assertEqual(row["patches"]["mask"]["strict"], 0)
            self.assertEqual(set(row["patches"]), {"exchange", "mask", "oracle", "wrong"})
            self.assertEqual(len(row["credit"]), 7)
            self.assertTrue(all(a > 0 and b > 0 for a, b in row["credit"]))
            copy = evaluate(net, groups, "cpu", True)
            self.assertEqual(len(copy["groups"]), 16)

    def test_restart_and_isolation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for cell in ("sequence_on", "packet_on"):
                out = root/cell
                record = run(out, 7410, cell, "cpu", mini=True)
                self.assertEqual(record, json.loads((out/"run.json").read_text()))
                self.assertFalse(any("confirmation" in r for r in record["rows"]))
                self.assertEqual(file_sha256(out/"endpoint.pt"), record["sha256"])
                state = torch.load(out/"endpoint.pt", weights_only=True)
                self.assertEqual(state["cursor"], 2)
                self.assertTrue(state["opt"]["state"])
                self.assertEqual(state["model"], record["design"]["restart"]["model"])
                self.assertEqual(state["model"], record["rows"][-1]["model"])
                with self.assertRaises(FileExistsError):
                    run(out, 7410, cell, "cpu", mini=True)
            with self.assertRaises(ValueError):
                run(root/"bad", 7412, "packet_off", "cpu", mini=True)
