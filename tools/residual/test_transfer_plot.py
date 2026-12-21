import csv
import unittest
from pathlib import Path
from xml.etree import ElementTree

from .transfer_plot import render


class Plot(unittest.TestCase):
    def test_coverage(self):
        with (
            Path(__file__).resolve().parents[2]
            / "docs/residual/dense1024/attribution.csv"
        ).open() as f:
            rows = list(csv.DictReader(f))
        svg = ElementTree.fromstring(render(rows))
        self.assertEqual(len(svg.findall("{*}circle")), 21)
        self.assertIn("+0.589", list(svg.itertext()))
        for bad in (
            rows[:-1],
            rows + rows[:1],
            [dict(rows[0], fresh_contribution_pp="nan")] + rows[1:],
        ):
            with self.assertRaises(ValueError):
                render(bad)
