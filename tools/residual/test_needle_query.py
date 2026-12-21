import unittest
from unittest.mock import patch

import torch

from .needle_query import measure, tables


class QueryTest(unittest.TestCase):
    def test_aligned(self):
        items = list(tables())
        self.assertEqual(len(items), 30)
        for cases in items:
            starts = [mask.index(1) for _, mask in cases]
            self.assertEqual(len(set(starts)), 1)
            j = starts[0]
            self.assertTrue(all(len(ids) - j == 17 for ids, _ in cases))
            for a, b in [(0, 1), (2, 3)]:
                self.assertEqual(
                    sum(
                        x != y
                        for x, y in zip(cases[a][0][:j], cases[b][0][:j], strict=True)
                    ),
                    1,
                )
            for a, b in [(0, 2), (1, 3)]:
                self.assertEqual(cases[a][0][j - 16 : j], cases[b][0][j - 16 : j])
                self.assertNotEqual(cases[a][0][j], cases[b][0][j])

    def test_constant(self):
        batch = next(tables())

        def constant(x):
            return torch.zeros((*x.shape, 128))

        with patch("tools.residual.needle_query.tables", return_value=[batch]):
            counts = measure(constant)
        self.assertEqual(counts["tables"], 1)
        for name in (
            "exact",
            "first",
            "query_changed",
            "swap_changed",
            "query_correct",
            "swap_correct",
            "prefix16",
        ):
            self.assertEqual(counts[name], 0)
