import unittest
import torch

from sss.suites.ascii_school.evidence_numbers import panels
from sss.suites.ascii_school.move_dialogue import WORDS, VOCAB
from .story_dialogue import TextModel
from .story_dialogue_corpus import EOD
from .evidence_numbers import Reader, pack, corrupt, measure, losses


class RoutedNumbers(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7310)
        words = WORDS+[EOD]+"has balls gets more gives away red blue green how many".split()
        vocab = {w.encode(): i for i, w in enumerate(dict.fromkeys(words))}
        self.reader = Reader(TextModel(True, [VOCAB["."], VOCAB["?"], VOCAB["<end>"]], 32, 64, 4, 2))
        practice, dev = panels(8, 4)
        self.data = pack(practice, vocab, "cpu")
        self.val = pack(dev, vocab, "cpu")

    def test_hard_forward_and_no_bypass(self):
        reader = self.reader
        x, q, ans, support = self.data
        pred = reader.scores(x)
        prev = ans[:, :-1].clamp_min(0)
        logits = reader.read(x, q, prev, pred)
        forced = reader.read(x, q, prev, pred, pred.argmax(1))
        torch.testing.assert_close(logits, forced, rtol=0, atol=0)
        pred.retain_grad()
        logits[:, 0, 1].sum().backward()
        self.assertGreater(pred.grad.norm().item(), 0.)
        reader.eval()
        old = reader.read(x, q, prev, pred, support)
        alternate = x.clone()
        for i, j in enumerate(support):
            alternate[i, 1] = 5
            alternate[i, 4+8*((j+1)%4)] = 9
        new = reader.read(alternate, q, prev, -pred, support)
        torch.testing.assert_close(old, new, rtol=0, atol=0)
        changed = reader.read(x, q, prev.roll(1, 0), pred, support)
        torch.testing.assert_close(old[:, 0], changed[:, 0])
        self.assertFalse(torch.equal(old, reader.read(x, q, prev, pred, (support+1)%4)))

    def test_withdrawal_and_controls(self):
        x = self.data[0]
        self.assertEqual(len(corrupt(x, "blind", 1).unique()), 1)
        self.assertTrue(torch.equal(corrupt(x, "shuffled", 1)[:, :3], x[:, :3]))
        left = losses(self.reader, self.data, "withdraw", 384)
        right = losses(self.reader, self.data, "withdraw", 385)
        self.assertGreater(float(left.detach()), float(right.detach()))
        torch.testing.assert_close(right, losses(self.reader, self.data, "free", 385))
        reports = measure(self.reader, self.val, "cpu")
        for scores in reports.values():
            self.assertEqual(scores["blind"]["groups"], 0)
            self.assertLessEqual(scores["joint"]["groups"], scores["learned"]["groups"])
