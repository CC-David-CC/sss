import unittest

import torch

from tools.residual.row_copy import decode, group
from tools.residual.row_match import oracle


class CopyReadout(unittest.TestCase):
    def test_tables(self):
        hashes = {
            oracle(group(split, i))
            for split in ("practice", "fresh")
            for i in range(48)
        }
        self.assertEqual(len(hashes), 96)

    def test_decode(self):
        labels = torch.arange(6).expand(1, 6, 6)
        x = torch.eye(6)[labels]
        predictions = decode(torch.cat([x, x.flip(2)]), labels)
        self.assertTrue(torch.equal(predictions, labels.flip(2)))
