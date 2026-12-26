import unittest
from itertools import product

from sss.suites.ascii_school.reader_factors import CELLS, SEEDS, schedule
from tools.residual.reader_factors import components, estimate


class Factors(unittest.TestCase):
    def test_schedule(self):
        rows = schedule(8)
        self.assertEqual(len(rows), 24)
        self.assertEqual(set(rows), {(i, j, k) for i, j, k in product(SEEDS, SEEDS, CELLS) if i != j})
        self.assertEqual(rows[:3], [(7612, 7613, "packet_route"), (7613, 7614, "packet_route_shift"),
                                    (7614, 7612, "sequence_route")])
        self.assertEqual(schedule(4), rows[:12])
        for bad in (0, 9, False):
            with self.assertRaises(ValueError):
                schedule(bad)

    def test_main_effects_and_controls(self):
        zero = {k: [0]*48 for k in product(SEEDS, repeat=2)}
        variation = {(i, j): [12*SEEDS.index(i)]*48 for i, j in zero}
        result = estimate(variation, zero, True)
        self.assertEqual(result["lead"], "initial")
        self.assertAlmostEqual(result["components"]["initial"], 1/6)
        self.assertEqual(result["components"]["interaction"], 0)
        self.assertFalse(result["reliable"])
        self.assertIsNone(estimate(variation, zero, False)["lead"])
        swapped = {(j, i): v for (i, j), v in variation.items()}
        self.assertEqual(estimate(swapped, zero, True)["lead"], "order")
        flat = estimate({k: [24]*48 for k in zero}, zero, True)
        self.assertIsNone(flat["lead"])
        self.assertTrue(flat["reliable"])

    def test_shared_table_draws_interaction_and_missing_cells(self):
        values = {(i, j): [24*(i == j), 0]*24 for i, j in product(SEEDS, repeat=2)}
        negative = {k: [0]*48 for k in values}
        result = estimate(values, negative, True)
        self.assertEqual(result["interval"], [0., 0.])
        self.assertAlmostEqual(result["components"]["interaction"], 1/18)
        self.assertIsNone(result["lead"])
        values.pop((7612, 7613))
        with self.assertRaises(ValueError):
            estimate(values, negative, True)
        with self.assertRaises(ValueError):
            components([[0]*3]*2)
