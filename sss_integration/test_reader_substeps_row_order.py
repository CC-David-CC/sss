"""Unchanged labels and correctly permuted location supervision."""

import unittest

import torch

from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_substeps_row_order import FORK, STEP, indices, present
from .reader_compose import encode, take
from .reader_substeps_row_order import batch


class Supervision(unittest.TestCase):
    def test_reencode_untouched_examples(self):
        bank = encode(training(panels()), "cpu")
        for t in (FORK, FORK+95, FORK+96, FORK+STEP, FORK+4*STEP-1):
            ids = indices(7612, t)
            _, actual = batch(7612, "original", t, ("C", ids), "cpu")
            for got, old in zip(actual, take(bank, torch.tensor(ids)), strict=True):
                self.assertTrue(torch.equal(got, old))

    def test_targets_and_match_planes_move_together(self):
        seed, t = 7613, FORK+96
        ids = indices(seed, t)
        _, original = batch(seed, "original", t, ("C", ids), "cpu")
        for arm in ("fixed", "varying"):
            _, (x, second, target, loc, match) = batch(seed, arm, t, ("C", ids), "cpu")
            self.assertTrue(torch.equal(second, original[1]))
            self.assertTrue(torch.equal(target, original[2]))
            self.assertFalse(torch.equal(x, original[0]))
            self.assertFalse(torch.equal(loc, original[3]))
            new = present(seed, arm, t, ids)
            before = present(seed, "original", t, ids)
            for i, (request, old) in enumerate(zip(new, before, strict=True)):
                order = [old.table.index(row) for row in request.table]
                self.assertEqual([order[j] for j in loc[i].tolist()], original[3][i].tolist())
                expected = original[4][i].index_select(1, torch.tensor(order))
                self.assertTrue(torch.equal(expected, match[i]))

    def test_no_fields_or_wrong_batch(self):
        ids = indices(7614, FORK)
        with self.assertRaises(ValueError):
            batch(7614, "fixed", FORK, ("V", ids), "cpu")
        with self.assertRaises(ValueError):
            batch(7614, "fixed", FORK, ("C", ids[::-1]), "cpu")
