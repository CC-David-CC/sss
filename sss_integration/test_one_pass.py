import unittest

import torch

from tools.residual.one_pass import layout, measure


class Identity(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.ModuleList([torch.nn.Identity() for _ in range(3)])
        self.examples = 0

    def forward(self, x):
        self.examples += len(x)
        return self.layers[2](torch.nn.functional.one_hot(x, 256).float())


class SinglePrompt(unittest.TestCase):
    def test_uninformative_last(self):
        model = Identity()
        last, span = measure(model, [])
        self.assertEqual(model.examples, (36 + 48) * 6)
        self.assertEqual(last["rows"], 48)
        self.assertGreater(span["exact"], 240)
        self.assertEqual(span["decoder_exact"], 288)

    def test_missing_rows(self):
        with self.assertRaises(ValueError):
            layout(b"Read the value next to A1. Give it exactly.")
