"""Tests of coordinate matching on synthetic responses, without any recorded model data."""

from dataclasses import replace
import unittest

import torch

from sss.suites.ascii_school.learned import key_choice as kc
from . import conditional_replay as r
from .conditional import configure, features


def fixture():
    left, right, side = kc.episodes("practice")[0]
    tape = torch.full((1, 2, 2, 2, 2, 12, 2), -1, dtype=torch.long)
    for t, pair in enumerate((left, right)):
        for i, rows in enumerate(pair):
            for rel in (0, 1):
                for key in kc.KEYS:
                    token = kc.supplied_reader(rows, key, 2*t + rel)
                    tape[0, t, i, t, rel, key] = torch.tensor(token)
    cases = list(r.queries((left, right), side))
    order = [int(case.first_rows == left[1]) for case in cases]
    panel = r.Replay(tape, torch.zeros(len(cases), dtype=torch.long), torch.tensor(order),
                     torch.tensor([c.first for c in cases]), torch.tensor([c.start for c in cases]),
                     torch.tensor([c.target() for c in cases]), tuple(c.rule for c in cases))
    return panel, cases


class Probe(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.inputs = None

    def forward(self, x):
        self.inputs = x.clone()
        logits = x.new_zeros((len(x), 2))
        return logits, logits


class FrozenReadout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        configure()
        cls.data, cls.cases = fixture()

    def test_query_edits_use_original_tables(self):
        self.assertEqual(len(self.cases), 96*7)
        for i in range(0, len(self.cases), 7):
            base, switch, stay, reverse, display, order, source = self.cases[i:i+7]
            for case in (switch, stay):
                self.assertEqual((base.first_rows, base.second_rows, base.first, base.rule),
                                 (case.first_rows, case.second_rows, case.first, case.rule))
                self.assertNotEqual(base.start, case.start)
                self.assertNotEqual(base.target()[0], case.target()[0])
                self.assertEqual(base.target()[1] == case.target()[1], case is stay)
                self.assertNotEqual(base.target()[2], case.target()[2])
            self.assertEqual(base.target()[0], reverse.target()[0])
            self.assertNotEqual(base.target()[1], reverse.target()[1])
            for case in (display, order, source):
                self.assertEqual(case.target(), base.target())
        report, mask = self.data.run()
        self.assertTrue(mask.all())
        self.assertEqual(report["strict"], 96)
        self.assertEqual(report["paths"], 672)
        self.assertEqual(report["reads"], 1344)

    def test_order_sensitive_index_and_first_stop(self):
        tape = self.data.tape.clone()
        tape[0, 0, 1, 0, :, :, 1] = -1
        report, _ = replace(self.data, tape=tape).run()
        self.assertEqual(report["valid_first"], 576)
        self.assertEqual(report["reads"], 1248)
        self.assertEqual(report["by_view"]["order"], 0)
        self.assertEqual(report["strict"], 0)
        tape = self.data.tape.clone()
        tape[0, 1, 0, 1, :, :, 1] = -1
        report, _ = replace(self.data, tape=tape).run()
        self.assertEqual((report["answers"], report["paths"], report["reads"]), (96, 96, 1344))

    def test_observed_key_and_lucky_answer(self):
        case = self.cases[0]
        tape = self.data.tape.clone()
        key, _, answer = case.target()
        changed = (key+1) % 12
        tape[0, 0, 0, 0, case.first, case.start, 0] = changed
        tape[0, 1, 0, 1, 0, changed, 0] = answer
        probe = Probe()
        report, _ = replace(self.data, tape=tape).run(probe)
        self.assertEqual(probe.inputs[0].tolist(), features(case.rule, changed))
        self.assertGreater(report["answers"], report["paths"])
        self.assertLess(report["correct_key"], 672)
        with self.assertRaises(ValueError):
            self.data.run(None, "shifted")

    def test_no_key_still_changes_the_second_read(self):
        probe = Probe()
        report, mask = self.data.run(probe, "denied")
        self.assertEqual(report["valid_final"], 672)
        self.assertEqual(report["answers"], 336)
        self.assertEqual(report["both"]["switch_query"], 0)
        self.assertFalse(mask.any())
        self.assertTrue(torch.equal(probe.inputs[0], probe.inputs[1]))
        self.assertTrue(torch.equal(probe.inputs[0], probe.inputs[2]))
        self.assertFalse(probe.inputs[:, :36:3].any())

    def test_reject_mismatched_reader(self):
        with self.assertRaises(ValueError):
            r.verify(dict(controls=dict(passed=True, reader="unrelated"), panels={}))
        with self.assertRaises(ValueError):
            r.verify(dict(controls=dict(passed=True, reader=r.MODEL), panels={}))
