import unittest

import torch

from sss.suites.ascii_school.reader_crossing import family
from sss.suites.ascii_school.structured_teaching import panels
from .reader_cache import answer, choose, generate, isolate, locate, prepare, renew
from .structured_teaching import Learner, batch


class Cache(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7693)
        self.net = Learner(True, 32, 64, 4, 8).eval()
        group = panels(24, 24)["validation"][0]
        self.x = batch(list(family(group, 0))[:8], "cpu")[0]

    @torch.inference_mode()
    def test_cache_and_write_replay(self):
        net, x = self.net, self.x
        bank, tokens, logits = prepare(net, x)
        out, scores = generate(net, bank, x[:, -1])
        self.assertTrue(torch.equal(out, tokens))
        torch.testing.assert_close(scores, logits, atol=.0001, rtol=.00001)
        torch.testing.assert_close(locate(net, x), net(x)[0][1][:, :, 2])
        table = x[:, 2:98].reshape(8, 24, 4)
        ix = torch.arange(8)
        pick = torch.stack((ix, 23-ix), 1)
        pair = isolate(net, x[:, :2], table, pick)
        for i in range(2):
            torch.testing.assert_close(pair[:, :, :, i], bank[ix, :, :, pick[:, i]])
        before = bank.clone()
        changed = x[ix ^ 1, :2]
        kv = renew(net, bank, changed, table, pick, "pair")
        self.assertFalse(torch.equal(kv, bank))
        self.assertTrue(torch.equal(before, bank))
        for name, j in (("keys", 1), ("values", 0)):
            partial = renew(net, bank, changed, table, pick, name)
            self.assertTrue(torch.equal(partial[:, :, j], bank[:, :, j]))
            self.assertTrue(torch.equal(partial[:, :, 1-j], kv[:, :, 1-j]))
        erase = renew(net, bank, changed, table, pick, "erase")
        self.assertEqual(float(erase[ix, :, 1, pick[:, 1]].abs().max()), 0)
        self.assertTrue(torch.equal(erase[ix, :, 0, pick[:, 1]], bank[ix, :, 0, pick[:, 1]]))
        with self.assertRaises(ValueError):
            isolate(net, x[:, :2], table, pick[:, :1].expand_as(pick))

    @torch.inference_mode()
    def test_no_complete_new_forward(self):
        net, x = self.net, self.x
        prior, _, _ = prepare(net, x)
        ranks = locate(net, x)
        calls = []
        hooks = [layer.qkv.register_forward_hook(lambda m, a, y: calls.append(y.shape[:2]))
                 for layer in net.layers]
        try:
            answer(net, prior, ranks, x[torch.arange(8) ^ 1, :2], x[:, 2:98].reshape(8, 24, 4), x[:, -1])
        finally:
            for hook in hooks:
                hook.remove()
        self.assertEqual(calls, [(8, 99)]*2+[(16, 6)]*8+[(8, 1)]*16)
        values = torch.zeros(8, 24)
        values[:, 23] = 1
        self.assertEqual(choose(values, values).tolist(), [[23, 0]]*8)
        self.assertEqual(choose(values, values, True).tolist(), [[23, 1]]*8)
