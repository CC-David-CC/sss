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

    def test_explicit_round_and_legacy_default(self):
        import json
        from contextlib import redirect_stdout
        from io import StringIO
        from . import session_lessons_t3 as adapter

        for number, extra in ((16, []), (32, ["--round", "32"])):
            out = StringIO()
            with patch("sys.argv", ["probe", "copies", "--k", "2", "--choice", *extra]), \
                    patch.object(adapter, "load", return_value=(None, "a", "b")) as load, \
                    patch.object(adapter, "recognize", return_value=dict(model="a")), \
                    patch.object(adapter, "file_sha256", return_value="b"), \
                    patch.object(torch, "set_num_threads"), patch.object(torch, "use_deterministic_algorithms"), \
                    redirect_stdout(out):
                adapter.main()
            rows = list(map(json.loads, out.getvalue().splitlines()))
            self.assertEqual([x["seed"] for x in rows], [5211, 5212, 5213])
            self.assertEqual([c.kwargs["round_number"] for c in load.call_args_list], [number]*3)
            for row in rows:
                if number == 32:
                    self.assertEqual((row["round"], row["step"]), (32, 2048))
                else:
                    self.assertNotIn("round", row)
                    self.assertNotIn("step", row)
