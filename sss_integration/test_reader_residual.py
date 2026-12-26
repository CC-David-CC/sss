import unittest

import torch

from sss.suites.ascii_school.structured_teaching import NUISANCE, panels
from .dnpa_probe import identity
from .reader_residual import diagnostic, exchange, replay, summarize
from .structured_teaching import Learner


class Residual(unittest.TestCase):
    def test_exchange_and_direction(self):
        x, y = torch.rand(2, 99, 8), torch.rand(2, 99, 8)
        a, b = exchange(x, y)
        self.assertTrue(torch.equal(a[:, :-1], x[:, :-1]))
        self.assertTrue(torch.equal(b[:, -1], x[:, -1]))
        self.assertTrue(torch.equal(exchange(a, b)[0], x))
        with self.assertRaises(ValueError):
            replay(torch.eye(2), torch.eye(2).flip(0))
        left, right = torch.eye(2), torch.eye(2).flip(0)
        row, _ = summarize(left, right, right, left, torch.tensor([0, 1]), torch.tensor([1, 0]))
        self.assertEqual((row["base"], row["inherit"], row["retain"]), (2, 2, 0))

    def test_unchanged_reader_and_final_cut(self):
        groups = panels(24, 24)["validation"][:3]
        for packet in (False, True):
            net = Learner(packet, 32, 64, 4, 8)
            before = identity(net)
            with self.assertRaises(ValueError):
                diagnostic(net, groups)
            result = diagnostic(net.eval(), groups, 2)
            self.assertEqual(before, identity(net))
            for k, edit in result["edits"].items():
                r = edit["cuts"][-1]
                self.assertEqual(r["inherit"], r["base"])
                if k in NUISANCE:
                    for reading in edit["cuts"]:
                        self.assertEqual(reading["retain"], reading["inherit"])
