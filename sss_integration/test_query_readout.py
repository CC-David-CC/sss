import unittest

import torch

from tools.residual.query_readout import credit, scores


class Readout(unittest.TestCase):
    def test_known_signal(self):
        torch.set_num_threads(1)
        labels = torch.arange(6).repeat(8, 1)
        signal = torch.eye(6).repeat(8, 1, 1)
        self.assertEqual(sum(scores(signal, labels)), 48)
        self.assertAlmostEqual(sum(scores(signal * 0, labels)), 8)
        self.assertAlmostEqual(
            sum(scores(signal, labels + torch.arange(8)[:, None] * 6)), 8
        )
        with self.assertRaises(ValueError):
            list(scores(signal[:-1], labels[:-1]))

    def test_joint(self):
        a = torch.tensor([0, 0, 1, 1, 2, 2])
        b = torch.tensor([0, 1, 0, 1, 0, 1])
        x = (a[:, None] == a).float()[None]
        y = (b[:, None] == b).float()[None]
        self.assertAlmostEqual(credit(x), 3)
        self.assertAlmostEqual(credit(y), 2)
        self.assertAlmostEqual(credit(x + y), 6)

    def test_independent_prediction(self):
        from tools.residual.query_readout import matrices

        labels = torch.arange(6).repeat(8, 1)
        x = torch.eye(6).repeat(8, 1, 1)
        a = next(matrices(x, labels, single=True))[0, 0]
        x[0, 1:] = 99
        b = next(matrices(x, labels, single=True))[0, 0]
        torch.testing.assert_close(a, b, atol=0, rtol=0)

    def test_neutral(self):
        from tools.residual.query_readout import masked, probes

        group = probes()[0]
        prompts = [d[: m.index(1)] for d, m in group]
        refs = {masked(p) for p in prompts}
        self.assertEqual(len(refs), 1)
        ref = refs.pop()
        for p in prompts:
            self.assertEqual(len(p), len(ref))
            self.assertEqual(p.splitlines()[1:], ref.splitlines()[1:])
            self.assertEqual(sum(a != b for a, b in zip(p, ref, strict=True)), 2)
