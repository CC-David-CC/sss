import unittest

import torch

from sss.suites.ascii_school.chat import END_TURN
from sss.suites.ascii_school.displacement import tables

from .ascii_query_position import move_question, split_errors


class QueryPosition(unittest.TestCase):
    def test_same_material(self):
        for _, w, o, base in tables():
            if w != 6 or o:
                continue
            for pair in base:
                data, mask = pair
                changed, cm = move_question(pair)
                end = mask.index(1) - 2
                start = data.index(b"Read the value")
                a, b = data[start:end].split(b"\n", 1)
                self.assertEqual(changed[start:end], b + b"\n" + a)
                self.assertEqual((changed[end:], cm), (data[end:], mask))

    def test_first_error(self):
        truth = torch.tensor([list(b"ABCDEF") + [END_TURN]] * 6)
        pred = truth.clone()
        pred[1, 0] = END_TURN
        pred[1, 3] = 67
        pred[2, 2] = END_TURN
        pred[3, 6] = 67
        pred[4, 1] = 65
        pred[5, 0] = 66
        logits = torch.nn.functional.one_hot(pred, 128)
        self.assertEqual(
            split_errors(logits, truth),
            ["complete", "stop0", "stop2", "delimiter", "char1", "char0"],
        )
