import unittest

import torch

from sss_integration.ascii_packed import binary, expand_binary
from tools.residual.precision_lift import convert


class PrecisionLift(unittest.TestCase):
    def test_first_move(self):
        x = torch.arange(-64, 64, dtype=torch.float32).view(2, 64)
        x[0, :32] = 0
        w = expand_binary(binary(x))
        y, d = convert(w, 2)
        self.assertTrue(torch.equal(w, y))
        self.assertEqual(
            (d["changed"], d["zeros"], d["code_bytes"], d["scale_bytes"]),
            (0, 32, 32, 16),
        )
        self.assertEqual(d["max_absolute_error"], 0)

    def test_non_nested_levels(self):
        x = torch.tensor([0, 1, -1, 2, -2, 3, -3, 0] * 4, dtype=torch.float32)
        q3, _ = convert(x, 3)
        self.assertTrue(torch.equal(x, q3))
        y, d = convert(q3, 4)
        self.assertFalse(torch.equal(q3, y))
        self.assertEqual(d["changed"], 16)
        self.assertGreater(d["max_absolute_error"], 0)
        self.assertLessEqual(d["max_absolute_error"], 3 / 14)

    def test_rejects_invalid(self):
        for x in (torch.full((32,), float("nan")), torch.zeros(31)):
            with self.assertRaises(ValueError):
                convert(x, 2)
