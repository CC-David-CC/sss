import unittest

import torch

from sss_integration.ascii_school_cuda import Small
from tools.residual.layer_probe import probes, trace, variation


class Layers(unittest.TestCase):
    def test_variation(self):
        z = torch.ones(2, 6, 3)
        z[1, ::2] *= -1
        self.assertEqual(variation(z).tolist(), [0, 1])
        with self.assertRaises(ValueError):
            variation(z[:, :5])

    def test_trace(self):
        model = Small(5, 32, 32, 1, 1, 8, 2).eval()
        model.eval_dtype = torch.float32
        group = probes()[0]
        values = trace(model, [group])
        self.assertEqual(len(values), 5)
        self.assertEqual(float(values[0][0][0]), 0)
        for layer in model.layers:
            self.assertFalse(layer.qkv._forward_hooks)
        with self.assertRaises(ValueError):
            trace(model, [group[:-1]])
