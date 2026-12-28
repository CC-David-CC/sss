"""Check exclusive classes against every pattern of two requests."""
from itertools import product
import unittest

from tools.residual.reader_row_loss import PARTS, errors, training


def cell(first, second, answer, edit):
    exact = answer & 3
    def record(mask):
        return dict(n=mask.bit_count(), exact=(mask & exact).bit_count())
    groups = dict(first_miss=record(3 ^ first), second_miss=record(first & ~second),
                  both=record(first & second))
    stages = [{}, dict(native=[first.bit_count(), 0]), dict(native=[0, second.bit_count()]),
              dict(common=dict(families=2), exact=exact.bit_count(),
                   edits=dict(order=dict(both=(exact & edit).bit_count())))]
    return dict(stages=stages, membership=dict(n=2), dependency=dict(native=groups))


class RowLoss(unittest.TestCase):
    def test_disjoint(self):
        for first, second, answer, edit in product(range(4), repeat=4):
            tally = errors(cell(first, second, answer, edit), 2)
            wanted = [0]*5
            for bit in (1, 2):
                if answer & bit:
                    j = 4 if edit & bit else 3
                elif not first & bit:
                    j = 0
                else:
                    j = 2 if second & bit else 1
                wanted[j] += 1
            self.assertEqual(wanted, [tally[k] for k in PARTS])

    def test_impossible_pair(self):
        bad = cell(1, 1, 1, 1)
        bad["stages"][-1]["edits"]["order"]["both"] = 2
        with self.assertRaises(ValueError):
            errors(bad, 2)
        with self.assertRaises(ValueError):
            errors(cell(0, 0, 0, 0), 3)

    def test_losses(self):
        rows = []
        for k in range(1, 5):
            means = [1., 2., 20.]+[0.]*5+[3., k]+[0.]*4
            rows.append(dict(step=12288+k*3072, interval={"C": dict(count=3072, mean=means)}))
        block = dict(rows=rows, design=dict(start=12288))
        values = list(training(block))
        self.assertEqual([r["second_cost"] for r in values], [1, 2, 3, 4])
        self.assertEqual([r["end"] for r in values], [15360, 18432, 21504, 24576])
        self.assertEqual(values[-1]["objective"], 2.375)
        self.assertEqual(values[-1]["grad_norm"], 20.)
        for bad in (-1., float("nan")):
            rows[-1]["interval"]["C"]["mean"][9] = bad
            with self.assertRaises(ValueError):
                list(training(block))
        rows.pop()
        with self.assertRaises(ValueError):
            list(training(block))
