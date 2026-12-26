import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.chat import ASSISTANT, END_TURN
from sss_integration.session_lessons_t3 import evaluate, recognize


class SessionAdapter(unittest.TestCase):
    def test_score_requires_every_target_including_stop(self):
        # Deliberately use the answers in the test double to check score alignment.
        for last, expected in [(END_TURN, 12), (0, 0)]:
            def scripted(net, x, loops, backward):
                y = torch.cat((x[:, 1:], torch.zeros_like(x[:, :1])), dim=1)
                end = (x != 0).sum(1) - 1
                y[torch.arange(len(x)), end] = last
                y[(x == ASSISTANT).cumsum(1) == 0] = 0
                return torch.nn.functional.one_hot(y, 128).float()
            with patch("sss_integration.session_lessons_t3.repeated", scripted):
                report = evaluate(None, "alignment fixture")
                self.assertEqual(report["passed"], expected)

    def test_equal_logits_cannot_earn_choice_credit(self):
        def tied(net, x, loops, backward):
            self.assertTrue((x[:, -1] == ASSISTANT).all())
            return torch.zeros((*x.shape, 128))
        with patch("sss_integration.session_lessons_t3.repeated", tied):
            result = recognize(None, "tied")
        self.assertEqual((result["ties"], result["passed"]), (32, 0))
