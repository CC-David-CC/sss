import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.chat import CALL, END_TURN
from sss.suites.ascii_school.t3_lookup import lookup_panel
from .ascii_t3_lookup import evaluate, normalize


class Evaluation(unittest.TestCase):
    def test_ignore_suffix_after_stop(self):
        self.assertEqual(normalize(torch.tensor([[CALL, END_TURN, 52, 51]])).tolist(),
                         [[CALL, END_TURN, -1, -1]])

    def test_steps_do_not_condition_generation_on_answer(self):
        pairs = lookup_panel("validation", False)[:6]
        expected = torch.tensor([list(x) for x, _ in pairs])
        widths = []

        def oracle(_, x, loops, k):
            # Margin evaluation also supplies the competing target prefix.
            if len(widths) < 7:
                self.assertTrue(torch.equal(x, expected[:, :x.size(1)]))
            else:
                self.assertTrue(torch.equal(x[:, :-6], expected[:, :-7]))
            widths.append(x.size(1))
            out = torch.zeros(len(x), x.size(1), 128)
            for i in range(x.size(1)):
                out[torch.arange(len(x)), i, expected[:, i+1]] = 10
            return out

        with patch("sss_integration.ascii_t3_lookup.repeated", side_effect=oracle):
            result = evaluate(None, 3, pairs, "cpu")
        self.assertEqual(widths[:7], list(range(expected.size(1)-7, expected.size(1))))
        self.assertEqual(result["groups"], 1)
        for key, edit in result["edits"].items():
            self.assertEqual(edit["both"], 1)
            self.assertEqual(edit["flips"], int(key in ("key", "needed")))
            if "directional" in edit:
                self.assertEqual(edit["directional"], 1)
