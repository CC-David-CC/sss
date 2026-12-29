"""Closed-form controls for the finite selector audit."""

import unittest

import torch

from . import finite_keys as f


class Member(torch.nn.Module):
    def forward(self, x):
        # Read the one row containing the observed key. Ties choose display row zero.
        rows = x[:, 36:].reshape(-1, 2, 2)
        z = x[:, :36].reshape(-1, 12, 3)
        match = (z[:, :, :1] * z[:, :, 1:]).sum(1).argmax(1)
        return rows[torch.arange(len(rows)), match], None


class FiniteAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f.configure()
        cls.data = f.domain()

    def test_oracle_and_cyclic_perturbation(self):
        out = f.audit(Member(), self.data)
        self.assertEqual(out["correct"], dict(
            real=22176, practice=768, other=21408, denied=11088, shifted=10080))
        for row in out["classes"]:
            self.assertEqual(row, dict(correct=5544, min_abs_gap=1, min_true_gap=1, gap_range=0))

    def test_labels_and_coverage(self):
        x, y, group, seen = self.data
        self.assertEqual(x.shape, (22176, 40))
        self.assertEqual(y.dtype, torch.long)
        self.assertEqual(torch.bincount(group[seen]).tolist(), [192]*4)
        self.assertEqual(torch.bincount(group[~seen]).tolist(), [5352]*4)
        self.assertEqual(torch.bincount(y).tolist(), [11088, 11088])
        self.assertTrue(torch.equal(y, (group % 2) ^ (group // 2)))
