import unittest

import torch

from sss.suites.ascii_school.move_dialogue import WORDS, VOCAB, source
from .story_dialogue import TextModel, adam, update, language_loss, mask_for, N
from .story_dialogue_corpus import encode, EOD, V


class TextControl(unittest.TestCase):
    def test_causal_packets_and_documents(self):
        net = TextModel(True, [3, 4, len(WORDS)], 32, 64, 4, 2)
        x = torch.tensor([[8, 9, 3, 10, 11, len(WORDS), 12, 13]])
        y = x.clone()
        y[0, 7] = 27
        p = mask_for(x, True, net.ends)[0, 0]
        s = mask_for(x, False, net.ends)[0, 0]
        self.assertEqual(p[4].nonzero().flatten().tolist(), [2, 3, 4])
        self.assertEqual(s[4].nonzero().flatten().tolist(), [0, 1, 2, 3, 4])
        self.assertFalse(p[6, :6].any() or s[6, :6].any())
        for net.packet in (False, True):
            torch.testing.assert_close(net(x)[:, :7], net(y)[:, :7], atol=0, rtol=0)
            y[0, 0] = 11
            torch.testing.assert_close(net(x)[:, 6], net(y)[:, 6], atol=0, rtol=0)
            y[0, 0] = x[0, 0]

    def test_full_size(self):
        with torch.device("meta"):
            net = TextModel(False, [3, 4, len(WORDS)])
        self.assertEqual(sum(p.numel() for p in net.parameters()), N)

    def test_same_init_and_training(self):
        previous = None
        raw = torch.tensor([g[:20] for g in source()[0][:4]])
        for kind in (True, False):
            torch.manual_seed(0)
            net = TextModel(kind, [3, 4, len(WORDS)], 32, 64, 4, 2)
            before = net.word.weight.detach().clone()
            if previous is not None:
                torch.testing.assert_close(before, previous, atol=0, rtol=0)
            previous = before
            update(net, adam(net), language_loss(net, raw))
            self.assertFalse(torch.equal(net.word.weight, before))
            torch.testing.assert_close(net(raw, last=True), net(raw)[:, -1])

    def test_unknown_word_fallback(self):
        vocab = {v.encode(): i for i, v in enumerate(WORDS+[EOD])}
        ids = encode(b"Box xyz.", vocab)
        self.assertEqual(ids, [VOCAB["box"], *(V-256+j for j in b"xyz"), VOCAB["."], len(WORDS)])
