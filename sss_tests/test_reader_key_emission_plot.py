"""Reconcile each bar and numeric annotation with the published single-read partition."""

import unittest
from xml.etree import ElementTree

from tools.residual import reader_key_emission_plot as chart


class KeyFigure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = (chart.ROOT/"key-emission.csv").read_text()

    def test_all_annotations(self):
        root = ElementTree.fromstring(chart.figure())
        self.assertEqual(root.attrib["role"], "img")
        labels = [t.text for t in root.findall(".//{*}text") if t.attrib.get("text-anchor") == "end"
                  and t.attrib["font-size"] == "14"]
        bars = [float(b.attrib["width"]) for b in root.findall(".//{*}rect") if b.attrib["height"] == "15"
                and float(b.attrib["y"]) > 194]
        values = []
        rows = [s.split(",") for s in self.table.splitlines()[1:]]
        first = [r for r in rows if r[3] == "fresh" and int(r[2])-int(r[0]) in (0, 3072)]
        for r in sorted(first, key=lambda r: (r[:3], -int(r[4]))):
            values.extend(map(int, r[9:12]))
        self.assertEqual(len(values), 72)
        self.assertEqual(labels, [f"{x:,}" for x in values])
        self.assertEqual(len(bars), 72)
        for value, bar in zip(values, bars):
            self.assertAlmostEqual(value, bar*6, delta=.004)

    def test_selected_points(self):
        rows = chart.selected(self.table)
        self.assertEqual(len(rows), 24)
        self.assertEqual(rows[24576, 7614, 3072, 30], (11, 31, 1110))
        self.assertEqual(rows[49152, 7613, 3072, 26], (38, 1114, 0))

    def test_missing_repeated_or_bad_stop(self):
        lines = self.table.splitlines()
        row = next(line for line in lines if ",fresh,30," in line)
        cells = row.split(",")
        cells[7] = "1151"
        for source in (self.table.replace(row+"\n", ""), self.table+row+"\n",
                       self.table.replace(row, ",".join(cells))):
            with self.assertRaises(ValueError):
                chart.selected(source)

    def test_fixed_figure(self):
        self.assertEqual((chart.ROOT/"key-emission.svg").read_text(), chart.figure())
