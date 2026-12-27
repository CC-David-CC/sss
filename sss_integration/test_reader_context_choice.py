import unittest

import torch

from sss.suites.ascii_school.reader_context_cues import MASK, bank
from sss.suites.ascii_school.reader_context_choice import observations, visible
from .dnpa_probe import identity
from .reader_context_choice import Read, measure
from .reader_substeps import initialized


class FrozenChoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.net, _ = initialized(7612, False, "cpu", True)
        cls.plans = {name: rows[:2] for name, rows in bank().items()}

    def test_frozen_and_measured(self):
        before = identity(self.net)
        state = torch.get_rng_state().clone()
        results = measure(self.net, self.plans, "cpu")
        self.assertEqual(identity(self.net), before)
        self.assertTrue(torch.equal(torch.get_rng_state(), state))
        self.assertFalse(any(p.grad is not None for p in self.net.parameters()))
        self.assertEqual(results["score_queries"], 2*6*2*(sum(range(8))+14))
        self.assertEqual(results["final_queries"], 6*(2*11+1))
        for panel in results["panels"].values():
            self.assertEqual(panel["0"]["ties"], 6)
            self.assertEqual(panel["missing"]["score_queries"], 0)
            self.assertEqual(panel["reverse"]["answer"], panel["7"]["answer"])
            self.assertEqual(panel["7"]["score_queries"], 84)
            self.assertEqual(panel["7"]["final_queries"], 6)

    def test_independent_logits_and_greedy_stop(self):
        item = observations(self.plans["same"], "1")[0]
        xs = [visible(item.query, 0), visible(item.query, 1)]
        reader = Read(self.net, "cpu")
        with torch.inference_mode():
            prompt = torch.tensor(xs)
            logits = self.net(prompt, None, torch.tensor([MASK]*2))[-1][0][:, 0]
            first = logits.argmax(-1)
            stop = self.net(prompt, None, first)[-1][0][:, 1].argmax(-1)
            self.assertEqual(reader.emit(xs), torch.stack((first, stop), dim=1).tolist())
            self.assertEqual(reader.score(xs, [14, 20]),
                             logits.log_softmax(-1)[[0, 1], [14, 20]].tolist())
