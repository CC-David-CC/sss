import unittest

import torch

from sss.suites.ascii_school.reader_compose import tables
from .dnpa_probe import identity
from .reader_decoding import evaluate, features, fit, interval, predict
from .structured_teaching import Learner


class Decoding(unittest.TestCase):
    def test_practice_labels_and_constant(self):
        x = torch.eye(12).repeat(3, 1)
        model = fit(x, x)
        self.assertEqual(model[0]["rank"], 11)
        self.assertTrue(torch.equal(predict(model, x).argmax(1), x.argmax(1)))
        constant = fit(torch.ones(len(x), 2), x)
        self.assertEqual(constant[0], dict(rank=0, ridge=1e-8))
        self.assertTrue(torch.allclose(predict(constant, torch.zeros(len(x), 2)), x.double().mean(0)))
        with self.assertRaises(ValueError):
            fit(x, x[:-1])

    def test_scores(self):
        yes = torch.ones(1152).bool()
        self.assertEqual(interval(yes, ~yes), dict(delta=1152, low=1152, high=1152))
        with self.assertRaises(ValueError):
            interval(yes, yes[:-1])

    def test_ordinary_states(self):
        for packet in (True, False):
            model = Learner(packet, 32, 64, 4, 8).eval()
            x = torch.zeros((4, 99), dtype=torch.long)
            with torch.inference_mode():
                states, logits, replies = features(model, x, 4)
                self.assertEqual(replies.shape, (4, 2))
                self.assertFalse(model.layers[3].out._forward_hooks)
                for k in logits:
                    self.assertTrue(torch.allclose(states[k] @ model.token.weight.T, logits[k]))

    def test_evaluation(self):
        model = Learner(True, 16, 32, 2, 8).eval()
        pin = identity(model)
        r = evaluate(model, tables())
        self.assertEqual(identity(model), pin)
        self.assertEqual(r["probes"]["solver"]["scores"]["practice"]["strict"], 1152)
        for k in ("query", "constant"):
            self.assertEqual(r["probes"][k]["scores"]["practice"]["strict"], 0)
        self.assertLessEqual(r["free"]["strict"], r["tied"]["block8"]["strict"])
