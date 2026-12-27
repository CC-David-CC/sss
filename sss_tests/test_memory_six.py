"""Audit the paired memory curves and both deterministic charts."""

import csv
from io import StringIO
import unittest
from xml.etree import ElementTree

from tools.residual.memory_million import GRID, HEADER, MILESTONES, validate
from tools.residual.memory_million_plot import render as curve
from tools.residual.memory_six import DATA, READERS, SOURCES, compare, render, summaries


class MemoryComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefix = (DATA/"through100k.csv").read_text()
        cls.texts = {k: (DATA/v).read_text() for k, v in SOURCES.items()}

    def test_all_three_formats(self):
        rows = compare(self.texts, self.prefix)
        self.assertEqual(set(rows), {(m, r) for m in SOURCES for r in READERS})
        for (mode, reader), series in rows.items():
            self.assertEqual(set(series), set(GRID))
            self.assertEqual({k for k, v in series.items() if v["fresh_live"]}, MILESTONES)
            self.assertEqual(series[125000]["examples"], "1000000")
            self.assertEqual(series[125000]["format"], mode)
            self.assertEqual(series[125000]["reader"], reader)

    def test_six_readers_preserve_observation_controls(self):
        rows = compare(self.texts, self.prefix)
        for series in rows.values():
            self.assertEqual(int(series[12500]["fresh_live"]), 128)
            self.assertEqual(series[125000]["port_trios"], "8")
            self.assertEqual({int(r["ops_all_calls"]) for r in series.values()}, {0})
            for step in MILESTONES:
                self.assertEqual(series[step]["new_ops_live"], "0")
            self.assertEqual(series[125000]["combined_live"], "0")
        for key, expected in (("fresh_live", [128]*4+[127, 128]), ("hidden", [11, 8, 13, 19, 17, 12]),
                              ("ops_first", [8, 16, 8, 10, 8, 8]), ("ops_given_results", [20, 25, 15, 30, 10, 11]),
                              ("new_ops_answers", [0, 1, 0, 1, 0, 0])):
            self.assertEqual([int(s[125000][key]) for s in rows.values()], expected)
        report = (DATA/"MILLION.md").read_text()
        tables = summaries(rows)
        self.assertEqual(len(tables), 3)
        for table in tables:
            self.assertEqual(report.count(table), 1)

    def test_regenerate_charts(self):
        pair = validate(self.texts["packet"], self.prefix)
        for name, svg in (("json1m", curve(pair)), ("six1m", render(compare(self.texts, self.prefix)))):
            self.assertEqual(svg, (DATA/(name+".svg")).read_text())
            root = ElementTree.fromstring(svg)
            self.assertTrue(root.tag.endswith("}svg"))
            self.assertFalse(any("href" in key for el in root.iter() for key in el.attrib))

    def test_crossed_or_missing_pair(self):
        crossed = dict(self.texts, sql=self.texts["packet"], packet=self.texts["sql"])
        for bad in (crossed, dict(self.texts, compact=self.texts["sql"]), {"sql": self.texts["sql"]}):
            with self.assertRaises(ValueError):
                compare(bad, self.prefix)

    def test_stalled_exposure(self):
        # Even matched costs within a pair are wrong if training did not advance.
        rows = list(csv.DictReader(StringIO(self.texts["packet"])))
        for arch in READERS:
            r = [v for v in rows if v["reader"] == arch]
            r[-1]["labels"] = r[-2]["labels"]
        stream = StringIO()
        w = csv.DictWriter(stream, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)
        with self.assertRaisesRegex(ValueError, "Missing training exposure"):
            compare(dict(self.texts, packet=stream.getvalue()), self.prefix)
