import unittest

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.structured_teaching import panels
from .reader_retarget import addresses, batch, cases, evaluate, intervene, locations, predicted, refresh
from .structured_teaching import Learner


class Retarget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = panels(24, 24)["validation"][:1]
        cls.x, _, cls.loc, _ = batch(cases(cls.groups), "cpu")

    def test_collision_and_cyclic_offset(self):
        ranks = torch.zeros(4, 24)
        ranks[:, 0] = 3
        ranks[:, 23] = 1
        self.assertEqual(addresses(ranks, "dual").tolist(), [[0, 23]]*4)
        self.assertEqual(addresses(ranks, "offset").tolist(), [[0, 1]]*4)
        self.assertEqual(addresses(torch.zeros_like(ranks), "dual").tolist(), [[0, 1]]*4)
        ranks[2, 0] = torch.nan
        with self.assertRaises(ValueError):
            addresses(ranks, "single")

    @torch.inference_mode()
    def test_known_locations_and_source_reversal(self):
        torch.manual_seed(7740)
        net = Learner(True, 32, 64, 4, 8).eval()
        x, loc = self.x, self.loc
        scores = F.one_hot(loc, 24).float()
        self.assertEqual(locations(scores, loc), dict(current=16, previous=16, ordered=16,
                                                       unordered=16, complete=1, collisions=0))
        ix = torch.arange(16) ^ 3
        for mode, policy in (("single", "recipient"), ("dual", "pair"), ("stale", "cross")):
            oracle = intervene(net, x, policy) if policy == "cross" else refresh(net, x, loc, loc, policy)
            actual = predicted(net, x, scores, mode)
            reverse = predicted(net, x[ix], scores[ix], mode)
            for a, b, c in zip(actual, oracle, reverse, strict=True):
                torch.testing.assert_close(a, b)
                torch.testing.assert_close(a[ix], c)
        stats = evaluate(net, self.groups)
        self.assertEqual(stats["controls"]["scan"], 1)
        self.assertEqual(len(stats["changes"]), 14)
        self.assertFalse(any(m._forward_hooks or m._forward_pre_hooks for m in net.modules()))
