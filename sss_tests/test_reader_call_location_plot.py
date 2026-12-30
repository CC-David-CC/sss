"""Check the location and value counts on independent synthetic fixtures."""

from itertools import product
import unittest
from xml.etree import ElementTree

from tools.residual.reader_call_location_plot import ARCHES, SEEDS, SPLITS, STEPS, plot, points


def fixture():
    for panel, seed, arch, step in product(SPLITS, SEEDS, ARCHES, STEPS):
        row = 1152 if step in (55296, 61440) else 12
        yield dict(panel=panel, seed=seed, arch=arch, step=step, row=row, strict=19,
                   exact=42 if panel == "fresh" else 99, stop=1152, n=1152)


class SingleReadPlot(unittest.TestCase):
    def test_all_readers_and_earliest_peak(self):
        rows = list(fixture())
        for panel in SPLITS:
            chart = plot(rows, panel)
            self.assertEqual(chart, plot(reversed(rows), panel))
            tree = ElementTree.fromstring(chart)
            self.assertEqual(len(tree.findall(".//{*}polyline")), 12)
            self.assertEqual(chart.count("Row peak · 55,296"), 6)
            self.assertEqual(chart.count("Last check · 73,728"), 6)
            self.assertEqual(chart.count(">42 answers<"), 12 if panel == "fresh" else 0)
            self.assertEqual(chart.count(">99 answers<"), 12 if panel == "validation" else 0)

    def test_overlapping_ranks_and_answers_are_not_assumed(self):
        rows = [dict(x, row=0) for x in fixture()]
        self.assertEqual(points(rows, "fresh")[7612, "packet", 49152], (0, 42, 19))

    def test_incomplete_or_impossible(self):
        rows = list(fixture())
        for bad in (rows[1:], rows+rows[:1]):
            with self.assertRaises(ValueError):
                plot(bad, "fresh")
        for key, value in (("n", 576), ("step", 49153), ("row", 1153), ("row", -1),
                           ("strict", 43), ("stop", 41), ("exact", -1)):
            with self.assertRaises(ValueError):
                plot([dict(rows[0], **{key: value})]+rows[1:], "fresh")
        with self.assertRaises(ValueError):
            plot(rows, "practice")
