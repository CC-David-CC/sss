import unittest
from copy import deepcopy

from tools.residual.audit_t3_lookup import audit
from tools.residual.t3_middle import matches


class Middle(unittest.TestCase):
    def test_identity_order_and_denominator(self):
        runs, _ = audit()
        first, second = runs[:2]
        sample = deepcopy(first)
        sample["depth"]["backward"] = 2
        matches(sample, first)
        matches(sample, second)
        for wrong in (first, runs[2]):
            with self.assertRaises(ValueError):
                matches(wrong, second)
        for field, value in (("paired", "0"*64), ("tokens", 12), ("qualified", True)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                other = deepcopy(sample)
                other["rounds"][2][field] = value
                matches(other, second)
        sample["rounds"][0]["skills"]["ascii.lookup"]["total"] += 1
        with self.assertRaises(ValueError):
            matches(sample, second)
