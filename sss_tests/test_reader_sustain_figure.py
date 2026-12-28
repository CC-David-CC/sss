"""Inspect the plotted counts on both clocks."""

from itertools import product
from xml.etree import ElementTree as XML
import unittest

from sss_tests.test_reader_sustain_timeline import fixture
from tools.residual.reader_sustain_figure import NAMES, OVERLAP, chart, checked, stack
from tools.residual.reader_sustain_timeline import (
    ANCHORS, ARMS, CUT, HISTORIES, OFFSETS, SEEDS, SPLITS, tables,
)


class SustainFigures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = tables(fixture())["history"]
        cls.cells = checked(cls.rows)

    def test_all_series_labeled(self):
        self.assertEqual(set(NAMES), set(HISTORIES))
        self.assertEqual(set(OVERLAP), {"joint", "joint_strict"})
        self.assertEqual(len(self.cells), 450)

    def test_joint_stack_does_not_count_a_shared_pass_twice(self):
        cell = dict(path=dict(correct=45), BA=dict(correct=50), both=dict(correct=20))
        self.assertEqual(stack(cell, "joint"), (20, (20, 25, 30)))

    def test_decode_concrete_bars(self):
        for panel, metric, anchor in (("fresh", "joint", 0), ("validation", "path", CUT),
                                      ("fresh", "joint_strict", CUT), ("validation", "BA_strict", 0)):
            doc = XML.fromstring(chart(self.rows, panel, metric, anchor))
            labels = [int(v.text) for v in doc.findall(".//{*}text") if v.text.isdecimal()]
            bars = [v for v in doc.findall(".//{*}g") if v.find("{*}title") is not None]
            keys = list(product(SEEDS, ARMS, (t for t in OFFSETS if t >= anchor)))
            self.assertEqual(len(labels), len(keys))
            for value, bar, (s, a, t) in zip(labels, bars, keys, strict=True):
                item = self.cells[s, panel, a, anchor, t]
                n, parts = stack(item, metric)
                self.assertEqual(value, n)
                heights = [int(float(rc.get("height"))*96/54) for rc in bar.findall("{*}rect")]
                self.assertEqual(heights, [96, *parts])
                self.assertIn(f"update +{t}.", bar.find("{*}title").text)
                self.assertLessEqual(sum(parts), 96)
            self.assertEqual(len(keys), (16 if anchor == 0 else 9)*9)

    def test_corrupt_totals_and_incomplete_population(self):
        for rows in (self.rows[1:], self.rows+[self.rows[0]]):
            with self.assertRaises(ValueError):
                checked(rows)
        for field in ("baseline", "returned", "elapsed", "shared", "n", "correct", "protected"):
            bad = self.rows[0].copy()
            bad[field] += 1
            with self.assertRaises(ValueError):
                checked([bad]+self.rows[1:])

    def test_invalid_selectors(self):
        for p, m, t in (("test", "joint", CUT), ("fresh", "AB", 1), (SPLITS[0], "wrong", 0)):
            with self.assertRaises(ValueError):
                chart(self.rows, p, m, t)
