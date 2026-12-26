from copy import deepcopy
import unittest

import torch

from .dnpa_memory import Run
from .dnpa_memory_drift import comparison, rank, step
from .dnpa_regularization import full_match
from . import test_dnpa_memory as fixture


class Counterfactuals(unittest.TestCase):
    def test_same_state_and_moments(self):
        data = fixture.MemoryTests()
        data.setUp()
        probe = (torch.arange(96).reshape(32, 3), torch.arange(32)%2,
                 torch.tensor(data.entry["query"]))
        for arm in ("exact", "chunk", "context"):
            run = Run(data.net, 6201, arm, "cpu")
            run.update(data.data, data.entry)
            original = deepcopy(run)
            _, _, moves = step(run, data.data, data.entry, probe)
            original.update(data.data, data.entry)
            self.assertTrue(full_match(run.state({}), original.state({})))
            if arm != "context":
                for metric in moves[arm].values():
                    self.assertEqual(metric["distance"], 0.)
            self.assertNotEqual(moves["exact"]["parameters"], moves["chunk"]["parameters"])

    def test_constant_and_orthogonal(self):
        self.assertEqual(rank(torch.ones(4, 3)), 0)
        self.assertAlmostEqual(rank(torch.eye(4)), 3.)
        self.assertIsNone(comparison(torch.zeros(2), torch.ones(2))["cosine"])
        self.assertEqual(comparison(torch.eye(2)[0], torch.eye(2)[1])["cosine"], 0.)
