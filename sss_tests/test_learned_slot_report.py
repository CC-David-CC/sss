"""No training. A paired effect must be identifiable from the same scored groups."""

import unittest
from types import SimpleNamespace

from sss.suites.ascii_school.learned.diagnose import transitions
from tools.residual.learned.slot_learning import paired, pointer


def row(hit, *, missing=False):
    members = {(t, 0, program, program): dict(strict=t in hit)
               for t in range(4) for program in ("AA", "AB", "BA", "BB")}
    if missing:
        del members[0, 0, "BA", "BA"]
    return SimpleNamespace(members=members)


class SlotReport(unittest.TestCase):
    def test_identical_totals_distinct_retention(self):
        initial = row({0, 1})
        scores = paired((initial, row({2, 3})), (initial, row({0, 1})))
        ba = scores["BA"]
        self.assertEqual((ba["control"]["after"], ba["treatment"]["after"]), (2, 2))
        self.assertEqual((ba["control"]["retained"], ba["treatment"]["retained"]), (0, 2))
        self.assertEqual(ba["contrast"]["delta"]["tables"], 4)
        self.assertEqual(ba["contrast"]["delta"]["mean"], .5)
        self.assertEqual(scores["familiar"]["n"], 12)
        self.assertEqual(scores["familiar_only"]["n"], 4)
        self.assertEqual(scores["familiar_crossing"]["n"], 8)

    def test_swap_one_for_one(self):
        left, right = row({0, 2}), row({1, 2})
        ba = paired((left, left), (right, right))["BA"]
        expected = transitions({0: True, 1: False, 2: True, 3: False},
                               {0: False, 1: True, 2: True, 3: False})
        self.assertEqual([ba["contrast"][k] for k in expected], [1]*4)
        self.assertEqual(ba["contrast"]["delta"]["numerator"], 0)

    def test_missing_group(self):
        start = row({2})
        with self.assertRaises(ValueError):
            paired((start, start), (start, row({2}, missing=True)))

    def test_tied_attention_and_lucky_instructions(self):
        obs = dict(reached=8, preferred=4, tied=1, correct_action=6, both=3, target_mass=5., ce_sum=3.)
        summary = pointer(obs, 8, 6)
        self.assertEqual(summary["preferred"], 4)
        self.assertEqual(summary["ties"], 1)
        self.assertEqual(summary["mean_target_mass"], .625)
        self.assertEqual(summary["correct_operation"]-summary["both"], 3)
        for bad in (dict(tied=5), dict(preferred=-1), dict(both=1), dict(ce_sum=float("nan")),
                    dict(reached=7), dict(correct_action=5)):
            with self.assertRaises(ValueError):
                pointer(dict(obs, **bad), 8, 6)

    def test_no_second_instruction(self):
        summary = pointer(dict(reached=0, preferred=0, tied=0, correct_action=0, both=0,
                               target_mass=0., ce_sum=0.), 0, 0)
        self.assertIsNone(summary["mean_target_mass"])
        self.assertIsNone(summary["mean_nats"])
