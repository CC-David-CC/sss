import unittest
import torch

from .ascii_school_cuda import Small, PROFILES, identity
from sss.suites.ascii_school.shapes import SHAPES, parameters


class DenseShapes(unittest.TestCase):
    def test_counts(self):
        for name, shape in SHAPES.items():
            with torch.device("meta"):
                net = Small(*shape)
            self.assertEqual(sum(p.numel() for p in net.parameters()), parameters(name))
            self.assertEqual(tuple(l.down.in_features for l in net.layers), shape[2])

    def test_reference(self):
        def init(shape):
            torch.manual_seed(4201)
            return identity(Small(*shape))

        self.assertEqual(init(SHAPES["flat"]), init(PROFILES["small"]))
