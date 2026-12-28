import csv
import io
import unittest
from xml.etree import ElementTree

from sss_tests.test_reader_output_contrasts import fixture
from tools.residual.reader_output_contrasts import N, PANELS, SEEDS, csv_bytes, tables
from tools.residual.reader_output_figure import COLUMNS, ORDER, plot


class CrossedFigure(unittest.TestCase):
    def setUp(self):
        self.rows = tables(fixture())["counts"]

    def test_all_cells_and_panels(self):
        for panel in PANELS:
            drawing = plot(self.rows, panel)
            reader = csv.DictReader(io.StringIO(csv_bytes(self.rows).decode()))
            self.assertEqual(drawing, plot(reader, panel))
            self.assertEqual(drawing, plot(reversed(self.rows), panel))
            root = ElementTree.fromstring(drawing)
            labels = [node.text for node in root.findall(".//{*}text")]
            self.assertEqual([s for s in labels if s in ORDER], list(ORDER)*len(SEEDS))
            ordered = {(x["seed"], x["cell"]): x for x in self.rows if x["panel"] == panel}
            expected = [str(ordered[s, c][k]) for s in SEEDS for c in ORDER for k, _, _ in COLUMNS]
            self.assertEqual([v for v in labels if v.isdecimal()], expected)

    def test_one_cross_does_not_change_another_panel(self):
        before = plot(self.rows, "validation")
        row = next(r for r in self.rows if r["panel"] == "fresh" and r["cell"] == "CP")
        row.update(direct_group=1, direct_path=1, b_returned=1, b_legal=1)
        self.assertEqual(plot(self.rows, "validation"), before)
        self.assertIn("+1 complete path", plot(self.rows, "fresh"))

    def test_incomplete_duplicate_unknown_or_impossible(self):
        for bad in (self.rows[1:], self.rows+self.rows[:1]):
            with self.assertRaises(ValueError):
                plot(bad, "validation")
        with self.assertRaises(ValueError):
            plot(self.rows, "practice")
        for k, n in (("n", 48), ("direct_path", 0), ("a_value", -1), ("b_returned", N+1)):
            with self.assertRaises(ValueError):
                plot([{**self.rows[0], k: n}, *self.rows[1:]], "fresh")
