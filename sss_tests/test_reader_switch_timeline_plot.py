import unittest
from itertools import product
from xml.etree import ElementTree

from tools.residual.reader_switch_timeline_plot import N, OFFSETS, PANELS, SEEDS, plot


def rows():
    for seed, panel, offset in product(SEEDS, PANELS, OFFSETS):
        x = 96-OFFSETS.index(offset)
        yield dict(seed=seed, panel=panel, offset=offset, step=49152+offset, n=N,
                   b_row=N, b_legal=x, b_returned=x-2, b_ranked=95, b_restricted=94,
                   b_value=N, a_value=94, direct_path=x-3, restricted_path=93,
                   value_path=94, toggled_path=1, direct_group=0, restricted_group=90, value_group=92)


class TimelinePlot(unittest.TestCase):
    def test_complete_panels(self):
        data = list(rows())
        for panel in PANELS:
            svg = plot(data, panel)
            tree = ElementTree.fromstring(svg)
            self.assertEqual(svg, plot(reversed(data), panel))
            self.assertIn(panel.capitalize(), tree.find("{*}desc").text)
            self.assertEqual(svg.count(">+3,072</text>"), 3)
            self.assertEqual(svg.count('height="11"'), 2*14*3*8)
            self.assertEqual(svg.count('width="0.000"'), 24)

    def test_incomplete_or_impossible(self):
        data = list(rows())
        for bad in (data[:-1], data+data[1:2]):
            with self.assertRaises(ValueError):
                plot(bad, "fresh")
        for edit in (dict(step=1), dict(n=576), dict(direct_path=0), dict(b_returned=95),
                     dict(toggled_path=2), dict(b_row=-1), dict(restricted_group=94)):
            with self.assertRaises(ValueError):
                plot([dict(data[0], **edit)]+data[1:], "validation")
