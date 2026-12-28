"""Check every label and stack against fictional trajectories."""

import unittest
from itertools import product
from xml.etree import ElementTree as XML

from sss_tests.test_reader_prevention_timeline import fake, tables
from tools.residual.reader_prevention_figure import (
    COLORS, LABELS, METRICS, N, SEEDS, SPLITS, TIMES, chart,
)


class PreventionFigure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = tables(fake())["history"]
        cls.values = {}
        for i, r in enumerate(cls.rows):
            j = TIMES.index(r["offset"])
            x = 75 - 8*j if j else 75
            y = (i % (8*j+1)) if j > 1 else 0
            z = i % 19 if j else 0
            r.update(protected=x, returned=y, acquired=z, correct=x+y+z, missing=75-x-y, never=21-z)
            cls.values[r["seed"], r["panel"], r["arm"], r["offset"], r["metric"]] = (x, y, z)

    def test_all_stacks_and_totals(self):
        for p, m in product(SPLITS, METRICS):
            svg = XML.fromstring(chart(self.rows, p, m))
            labels = [int(n.text) for n in svg.findall(".//{*}text") if n.text.isdigit()]
            pieces = [(n.get("fill"), round(float(n.get("width"))*N/84))
                      for n in svg.findall(".//{*}rect") if n.get("height") == "13"
                      and n.get("fill") in COLORS]
            raw = [self.values[s, p, a, t, m] for s, a, t in product(SEEDS, LABELS, TIMES)]
            self.assertEqual(labels, list(map(sum, raw)))
            self.assertEqual(pieces, [(c, v) for bar in raw for c, v in zip(COLORS, bar, strict=True)])

    def test_panel_and_grid(self):
        for rows, panel in [(self.rows, "blind"), (self.rows[:-1], "fresh"),
                            (self.rows+[self.rows[1]], "fresh")]:
            with self.assertRaises(ValueError):
                chart(rows, panel)

    def test_reject_false_returns(self):
        for i, values in ((0, dict(protected=74, returned=1)), (1, dict(correct=91)),
                          (2, dict(protected=75, returned=0, acquired=0, correct=75,
                                   missing=0, never=21)), (5, dict(dose=99))):
            rows = self.rows.copy()
            rows[i] = dict(rows[i], **values)
            with self.assertRaises(ValueError):
                chart(rows, "fresh")
