import unittest

import torch

from sss.suites.ascii_school.retrieval import key_swaps

from .ascii_same_table import metrics, oracle, screen
from .test_ascii_recurrent import tiny


class SameTable(unittest.TestCase):
    def test_delimiters_in_values(self):
        rows = []
        for (_, _, pos), pair in key_swaps():
            rows.append(pair)
            if pos == 5:
                self.assertTrue(oracle(rows))
                rows = []
        self.assertFalse(rows)

    def test_same_table(self):
        group = [pair for (i, tool, k), pair in key_swaps(1) if not tool]
        self.assertTrue(oracle(group))
        with self.assertRaises(ValueError):
            oracle([group[0]] * 6)
        seq, mask = group[0]
        with self.assertRaises(ValueError):
            oracle([(seq[:-2] + bytes([seq[-2] ^ 1]) + seq[-1:], mask)] + group[1:])
        model = tiny().eval()
        model.eval_dtype = torch.float32
        rows = screen(model, 2)
        self.assertEqual([r["tool"] for r in rows], [False, True] * 2)

    def test_constant_wrong_and_right(self):
        target = torch.arange(6)
        p = torch.eye(128)[:6]
        correct = torch.ones(6, dtype=torch.bool)
        a = metrics(p, target, correct)
        self.assertEqual(
            (a["shift"], a["first"], a["changed"], a["exact"]), (1, 6, 15, 6)
        )
        b = metrics(p.roll(1, 0), target, ~correct)
        self.assertEqual((b["first"], b["changed"], b["exact"]), (0, 15, 0))
        self.assertAlmostEqual(b["shift"], -0.2)
        c = metrics(p[:1].repeat(6, 1), target, ~correct)
        self.assertEqual((c["shift"], c["first"], c["changed"]), (0, 1, 0))

    def test_displaced_rows(self):
        from sss.suites.ascii_school.displacement import tables

        for _, width, offset, group in tables():
            self.assertTrue(oracle(group, width, offset))
            with self.assertRaises(ValueError):
                oracle(group, width, 3 - offset)

    def test_copy_control(self):
        from sss.suites.ascii_school.displacement import tables

        from .ascii_displacement import copies, replay_inputs
        from .ascii_school_cuda import materialize

        group = next(tables(1))[3]
        dest = [2, 2, 2, 2, 2, 2]
        replay = replay_inputs(group, dest)
        for (data, mask), (new, _) in zip(group, replay, strict=True):
            start = mask.index(1)
            self.assertEqual(data[:start], new[:start])
            self.assertEqual(new[start:], group[2][0][start:])
        _, y = materialize(replay, "cpu")
        out = torch.nn.functional.one_hot(y.clamp_min(0), 128).float()
        from unittest.mock import patch

        with patch("sss_integration.ascii_displacement.repeated", return_value=out):
            exact = torch.arange(6) == 2
            first = out[:, group[0][1].index(1) - 1]
            self.assertEqual(copies(None, group, dest, first, exact), dest)
            out[0, group[0][1].index(1)] = 0
            self.assertEqual(copies(None, group, dest, first, exact), [-1] + dest[1:])
