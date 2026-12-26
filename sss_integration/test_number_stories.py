import unittest
import torch

from sss.suites.ascii_school.move_dialogue import WORDS, VOCAB
from .story_dialogue import TextModel
from .story_dialogue_corpus import EOD
from .number_stories import pack, checks, report


class Numbers(unittest.TestCase):
    def test_controls_and_causal_scoring(self):
        vocab = {s.encode(): i for i, s in enumerate(WORDS+[EOD])}
        examples = [("What is 2+2?", "4"), ("one apple", "14")]
        x, y = pack(examples, vocab, "cpu")
        a, b = pack(examples, vocab, "cpu", "blind")
        self.assertTrue(torch.equal(a[0, :2], a[1, :2]))
        self.assertEqual((y != -100).sum().item(), 5)
        self.assertEqual((b != -100).sum().item(), 5)
        self.assertEqual(pack(examples, vocab, "cpu", "pilot_shift")[0][0, 1], x[1, 1])
        panel = [("apple", "1")]*48 + [("pear", "8")]*48
        panel[40] = ("toy", "9")
        shuffled, target = pack(panel, vocab, "cpu", "shuffled")
        normal, gold = pack(panel, vocab, "cpu")
        self.assertEqual(shuffled[0, 1], normal[40, 1])
        self.assertEqual(shuffled[48, 1], normal[48, 1])
        self.assertTrue(torch.equal(target[target != -100], gold[gold != -100]))
        good = torch.nn.functional.one_hot(y.clamp_min(0), 4096)
        self.assertTrue(checks(good, y).all())
        good[y == VOCAB["<end>"]] = 0
        self.assertFalse(checks(good, y).any())
        for packet in (False, True):
            net = TextModel(packet, [VOCAB["?"]], 32, 64, 4, 2)
            logits = net(x)
            for i in range(2):
                j = (y[i] != -100).nonzero()[0, 0].item()
                torch.testing.assert_close(logits[i, j], net(x[i:i+1, :j+1], last=True)[0])

    def test_strict_scoring(self):
        hits = torch.ones(288, dtype=torch.bool)
        hits[0] = False
        reading = report(hits)
        self.assertEqual(reading["scores"]["addition"], 47)
        self.assertEqual(reading["pairs"]["addition"], 11)
        self.assertFalse(reading["digits"])
        self.assertTrue(reading["words"])
