import unittest
from itertools import islice

import torch

from sss.suites.ascii_school.chat import END_TURN

from .lookup_errors import classify, key_swaps, materialize


class Failure(unittest.TestCase):
    def test_split(self):
        cases = [p for _, p in islice(key_swaps(), 6)]
        _, y = materialize(cases, "cpu")
        j = cases[0][1].index(1) - 1
        pred = y.clamp_min(0)
        pred[0, j] = y[1, j]
        pred[1, j + 1] = END_TURN
        pred[2, j + 6] = ord("x")
        pred[3, j] = END_TURN
        pred[4, j + 2] = ord("Z") if y[4, j + 2] != ord("Z") else ord("Y")
        scores = torch.nn.functional.one_hot(pred, 128).float()
        result = classify(lambda _: scores, cases)
        for key in (
            "char0",
            "stop1",
            "delimiter",
            "stop0",
            "char2",
            "complete",
            "other_row",
            "outside",
        ):
            self.assertEqual(result[key], 1, key)
        self.assertEqual(result["first"], 4)
        with self.assertRaises(ValueError):
            classify(lambda _: scores * float("nan"), cases)
