import unittest

from sss.suites.ascii_school.displacement import tables
from tools.residual.position_receipt import prompt_id, validate_failures


class QueryPosition(unittest.TestCase):
    def test_prompt_identity(self):
        group = next(tables())[3]
        length, before = prompt_id(group, "before")
        size, after = prompt_id(group, "after")
        self.assertEqual(length, size)
        self.assertNotEqual(before, after)

    def test_mismatched_greedy_outcomes(self):
        row = {
            "first": 1,
            "exact": 0,
            "chosen": [3] * 6,
            "failures": ["char0"] * 3 + ["stop1", "stop0", "char0"],
            "distinct": 1,
            "changed": 0,
            "correct_p": 0.1,
            "shift": 0,
        }
        validate_failures(row)
        for key, bad in [
            ("exact", 1),
            ("failures", ["char0"] * 6),
            ("chosen", [0] * 6),
            ("failures", ["stop6"] * 6),
            ("failures", []),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_failures({**row, key: bad})
