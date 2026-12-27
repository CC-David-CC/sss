"""Verify the disjoint outcomes, aligned histories and checked-in chart."""

import unittest
from xml.etree import ElementTree

from tools.residual.reader_substeps_field_switch import ROOT
from tools.residual.reader_substeps_switch_chart import FORKS, SEEDS, TOTAL, chart, partition, series


class SwitchChart(unittest.TestCase):
    def test_missed_locations_can_still_give_correct_answers(self):
        cell = dict(membership=dict(n=100), stages=[
            {}, dict(native=[70, 0]), dict(native=[0, 52]), dict(common=dict(families=100), exact=30)],
            dependency=dict(native=dict(both=dict(n=42, exact=20),
                                        second_miss=dict(n=28, exact=7),
                                        first_miss=dict(n=30, exact=3))))
        self.assertEqual(partition(cell, 100), (20, 10, 22, 21, 27))
        with self.assertRaises(ValueError):
            partition(cell, 99)
        cell["dependency"]["native"]["first_miss"]["exact"] = 4
        with self.assertRaises(ValueError):
            partition(cell, 100)

    def test_all_eight_intervals_fit_and_missing_cells_fail(self):
        data = {(s, f, a): [(n, 0, 0, 0, 0)]*8 for s in SEEDS for f, n in TOTAL.items() for a in FORKS}
        tree = ElementTree.fromstring(chart(data, 24576))
        self.assertEqual(len(tree.findall(".//{*}rect/{*}title")), 480)
        data[7612, "familiar", 24576].pop()
        with self.assertRaises(ValueError):
            chart(data, 24576)
        data.pop((7612, "familiar", 24576))
        with self.assertRaises(ValueError):
            chart(data, 24576)
        for bad in (0, 6143, 27648):
            with self.assertRaises(ValueError):
                series(bad)

    def test_first_two_pairs(self):
        data = series(6144)
        self.assertEqual(data[7614, "familiar", 24576][-1], (1722, 0, 6, 0, 0))
        self.assertEqual(data[7614, "omitted", 49152][-1], (0, 59, 0, 0, 517))
        self.assertEqual(chart(data, 6144), (ROOT/"switch-locations-6144.svg").read_text())
