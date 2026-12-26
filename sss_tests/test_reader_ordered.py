from copy import deepcopy
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ordered import FOLDS, order
from tools.residual.reader_ordered import census, dependency, design, retained, schedule


class OrderedAudit(unittest.TestCase):
    def test_masks_and_order(self):
        left, right = [0]*576, [0]*576
        for i in (0, 10, 11, 12, 575):
            left[i] = 1
        for i in (0, 10, 12, 26, 575):
            right[i] = 1
        self.assertEqual(retained(left, right), [2, 1]+[0]*45+[1])
        for bad in (right[:-1], right*2, [False]*576, [2]*576):
            with self.assertRaises(ValueError):
                retained(left, bad)
        self.assertEqual(schedule(1), [(7612, "packet_answer"), (7613, "packet_trace"),
                                       (7614, "packet_both")])
        self.assertEqual(len(set(schedule(16))), 48)
        with self.assertRaises(ValueError):
            schedule(17)

    def test_graphs(self):
        data = tables()
        pins = set()
        for fold in FOLDS:
            reference, values = design(data, 7612, fold)
            pins.add(reference["practice"])
            self.assertEqual(reference["order"], digest(order(7612)))
            self.assertEqual(len(values), 6)
            for _, a, b, joint, repeat in values:
                self.assertLessEqual(joint, min(a, b))
                self.assertGreaterEqual(repeat, 0)
            base, sizes, repeated = census(data, fold)["validation"]
            self.assertEqual(base, 576)
            self.assertEqual(sum(sizes.values()), 576)
            if fold in ("AB", "BA"):
                self.assertEqual(repeated["omitted"], 0)
            else:
                self.assertGreater(repeated["omitted"], 0)
        self.assertEqual(len(pins), 4)

    def test_dependency_bounds(self):
        row = dict(first_miss=dict(n=1, exact=0), second_miss=dict(n=2, exact=1), both=dict(n=3, exact=2))
        parts = dict(native=row, helper=deepcopy(row))
        stages = [{}, dict(native=[5, 1], helper=[5, 1]), dict(native=[0, 4], helper=[0, 4]), dict(exact=3)]
        dependency(parts, stages, 6)
        for k in ("n", "exact"):
            bad = deepcopy(parts)
            bad["helper"]["first_miss"][k] += 1
            with self.assertRaises(ValueError):
                dependency(bad, stages, 6)
        stages[2]["native"][1] = 5
        with self.assertRaises(ValueError):
            dependency(parts, stages, 6)
