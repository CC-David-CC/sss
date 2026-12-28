"""Clock, pairing and denominator checks for E2 position teaching."""

import unittest

from sss.suites.ascii_school.learned.ledger import key
from sss.suites.ascii_school.learned.slot_learning import LABEL, coefficient, identify, validate_interval


class Registration(unittest.TestCase):
    def test_horizon(self):
        self.assertEqual([coefficient(i) for i in (0, 3071, 3072, 6144, 9216, 12287)],
                         [.25, .25, .25, .125, 0, 0])
        self.assertEqual(sum(coefficient(i) > 0 for i in range(12288)), 9216)
        for i in (True, -1, 12288, 0.3):
            with self.assertRaises(ValueError):
                coefficient(i)

    def test_pair(self):
        base = key("E2", "a"*64, "c"*64, "binary", 30451712, 7613, "b"*64, "d"*64)
        new = identify(base)
        self.assertEqual(new["experiment"], LABEL)
        self.assertNotEqual(base["protocol"], new["protocol"])
        self.assertEqual(new, dict(base, experiment=LABEL, protocol=new["protocol"]))
        for changed in (dict(seed=7615), dict(arm="balanced"), dict(size=30482944), dict(experiment=LABEL)):
            with self.assertRaises(ValueError):
                identify(dict(base, **changed))

    def test_no_late_credit(self):
        result = dict(steps=256, loss=1., selector=dict(first=0., last=0., action_ce=1., decisions=0,
                                                       supervised=0, slot_ce=None))
        validate_interval(result, 9216)
        for bad in (dict(supervised=1), dict(action_ce=.99), dict(decisions=10), dict(slot_ce=0.)):
            with self.assertRaises(ValueError):
                validate_interval(dict(result, selector=dict(result["selector"], **bad)), 9216)
