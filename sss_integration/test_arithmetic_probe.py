"""Exercise the exact prompts and two deliberately different response controls."""

import unittest
import torch

from sss.suites.ascii_school.move_dialogue import VOCAB, WORDS
from .arithmetic_probe import arithmetic, prompts
from .story_dialogue_corpus import EOD, V


class Dummy:
    def __init__(self, oracle, n):
        self.word = torch.nn.Embedding(1, 1)
        self.oracle, self.n = oracle, n

    def __call__(self, x, last):
        assert last
        out = torch.zeros(len(x), V)
        if x.size(1) == self.n:
            for i in range(len(x)):
                a, b = divmod(i, 5)
                out[i, V-256+ord(str(a+b if self.oracle else 4))] = 1
        else:
            out[:, VOCAB["<end>"]] = 1
        return out


class Arithmetic(unittest.TestCase):
    def test_prompts_and_controls(self):
        vocab = {w.encode(): i for i, w in enumerate(WORDS + [EOD])}
        for i in range(len(vocab), V-256):
            vocab[f"padding-{i}".encode()] = i
        raw = prompts(vocab, False)
        self.assertEqual((raw[12][0], raw[12][2]), ("What is 2+2?", "4"))
        self.assertEqual(len({row[0] for row in raw}), 25)
        for wrapped in (True, False):
            panel = prompts(vocab, wrapped)
            n = len(panel[0][1])
            self.assertEqual(n, len(raw[0][1])+2*wrapped)
            for solver, count in ((True, 25), (False, 5)):
                result = arithmetic(Dummy(solver, n), vocab, wrapped)
                self.assertEqual(result["correct_first"], count)
                self.assertEqual(result["two_plus_two"], ["4"])
                self.assertTrue(result["starts_correct"])
