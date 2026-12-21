import csv
import unittest
from pathlib import Path
from xml.etree import ElementTree

from .grid_speed import chart, summarize


class Acquisition(unittest.TestCase):
    def test_snapshot(self):
        root = Path(__file__).resolve().parents[2] / "docs/residual/rate-grid-225"
        with (root / "rounds.csv").open() as f:
            raw = list(csv.DictReader(f))
        rows = list(summarize(raw))
        with (root / "grid.csv").open() as f:
            for r, g in zip(rows, csv.DictReader(f), strict=True):
                self.assertEqual((r["mode"], r["rate"]), (g["mode"], float(g["rate"])))
                self.assertEqual(r["late"], float(g["fresh"]) if g["fresh"] else None)
        self.assertEqual(len(rows), 88)
        self.assertEqual(chart(rows).count("pending"), 39)
        ElementTree.fromstring(chart(rows))
        with self.assertRaises(ValueError):
            list(summarize(raw + raw[:1]))
        with self.assertRaises(ValueError):
            list(summarize([dict(raw[0], seconds="nan"), *raw[1:]]))
