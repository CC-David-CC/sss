import unittest
import torch

from sss.suites.ascii_school.reader_ports import alphabet
from .dnpa_probe import identity
from .reader_mixed import evaluate, preference
from .structured_teaching import Learner


class Mixed(unittest.TestCase):
    def test_content_shortcut(self):
        symbols = alphabet(7511)
        a, b = symbols[0], symbols[12]
        truth = torch.tensor([[a, 3], [b, 3]])
        candidates = torch.tensor([[a, b], [b, a]])
        logits = torch.zeros(2, 32)
        logits[:, a] = 5
        output = torch.tensor([[a, 3], [a, 3]])
        stats = preference(truth, candidates, logits, output, symbols)
        self.assertEqual(stats["base"], dict(n=1, base=1, extra=0, other=0, exact=1, margin=5.))
        self.assertEqual(stats["extra"], dict(n=1, base=1, extra=0, other=0, exact=0, margin=-5.))
        with self.assertRaisesRegex(ValueError, "competitor"):
            preference(truth, torch.zeros_like(candidates), logits, output, symbols)

    def test_mixed_neural_generation(self):
        for packet in (False, True):
            torch.manual_seed(7512)
            net = Learner(packet, 32, 64, 4, 8).requires_grad_(False).eval()
            pin = identity(net)
            scores = evaluate(net, 7512)
            self.assertEqual(identity(net), pin)
            self.assertEqual(scores["controls"]["oracle"], 192)
            self.assertEqual(set(scores["demand"]), set(scores["reads"]) | {"free"})
            self.assertEqual(len(scores["delta"]), 12)
            for pair in scores["demand"].values():
                for point in pair.values():
                    self.assertEqual(point["n"], 96)
                    self.assertEqual(point["base"]+point["extra"]+point["other"], 96)
