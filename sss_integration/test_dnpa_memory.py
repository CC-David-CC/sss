import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.dnpa_binding import schedule
from sss.suites.ascii_school.dnpa_fields import record, payloads
from sss.suites.ascii_school.dnpa_memory import CUTS, select
from sss.suites.ascii_school.dnpa_pairs import table
from .dnpa_binding import labels, tensors
from .dnpa_memory import Run
from .dnpa_student import Student


class MemoryTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(613)
        self.net = Student().eval().requires_grad_(False)
        self.entry = schedule(6201, "balanced")[0]
        rows = []
        for i in self.entry["order"]:
            t = table("practice", i)
            tag = i//6 % 2
            rows.append(dict(record(t, payloads(t, "practice", i)), tags=[tag]*24, oracle_tag=tag))
        self.data = tensors(rows, "cpu")

    def test_exact_recovery_and_zero_controls(self):
        outcomes = {}
        for arm in ("exact", "chunk", "suffix", "mean", "dni", "context", "shifted"):
            run = Run(self.net, 6201, arm, "cpu")
            event = run.update(self.data, self.entry)
            self.assertEqual(event["calls"], 128 if arm == "exact" else 64)
            self.assertEqual(event["reference_calls"], 64)
            self.assertEqual(event["gradient"][3] == 0, arm == "exact")
            self.assertEqual(len(event["boundary"]), 15)
            self.assertEqual(bool(run.model.gate.abs().sum()), arm == "exact")
            outcomes[arm] = event
        for arm in ("mean", "dni", "context", "shifted"):
            self.assertEqual(outcomes[arm]["gradient"], outcomes["chunk"]["gradient"])

    def test_predictions_precede_current_late_targets(self):
        for arm in ("context", "semantic"):
            run = Run(self.net, 6201, arm, "cpu")
            seen = []
            predict = run.pred.estimate

            def estimate(h, end, *args):
                self.assertFalse(h.requires_grad)
                seen.append(end)
                return predict(h, end, *args)

            def target(*args):
                self.assertEqual(tuple(seen), CUTS)
                return labels(*args)

            with patch.object(run.pred, "estimate", side_effect=estimate), patch(
                    "sss_integration.dnpa_memory.labels", side_effect=target):
                run.update(self.data, self.entry)
            self.assertEqual(tuple(seen), CUTS)
            self.assertEqual(int(run.pred.counts.sum()), 40 if arm == "semantic" else 8)

    def test_pilot_rule(self):
        def rows(values):
            return [dict(step=t, validation=dict(groups=g)) for t, g in zip((16, 24, 32), values)]
        curves = dict(exact=rows([47, 48, 48]), chunk=rows([0, 29, 28]))
        self.assertEqual(select(curves), (32, True))
        curves["chunk"][-1]["validation"]["groups"] += 1
        self.assertEqual(select(curves), (24, False))
