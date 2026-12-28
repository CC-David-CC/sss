from itertools import product
from xml.etree import ElementTree
import unittest

from tools.residual.reader_route_combined_plot import PANELS, indexed, plot, schedule


def fixture():
    # An identifiable success requiring both changes on the original.
    for (t, s, arm), p, f, q, m in product(
            schedule(), PANELS, ("repeat", "row"), ("BA", "AB"), ("exact", "strict")):
        z = int(m == "exact")
        yield dict(step=t, seed=s, arm=arm, panel=p, first=f, program=q, metric=m,
                   base=0, first_only=0, key_only=0, together=z,
                   base_first=0, base_key=0, together_first=0, together_key=0,
                   together_only_min=z, together_only_max=z,
                   negative_first=0, negative_key=0,
                   together_negative_first=0, together_negative_key=0,
                   excluded_min=z, excluded_max=z)


class Chart(unittest.TestCase):
    def test_both_panels(self):
        rows = list(fixture())
        self.assertEqual(len(indexed(rows)), 288)
        for panel in PANELS:
            body = plot(iter(rows), panel)
            self.assertEqual(body, plot(reversed(rows), panel))
            tree = ElementTree.fromstring(body)
            self.assertIn(panel.capitalize()+" tables", tree.find("{*}desc").text)
            self.assertIn("196,608 updates", body)
            self.assertIn("245,760 updates", body)

    def test_complete_grid(self):
        rows = list(fixture())
        for data in (rows[1:], rows+[rows[0]], [dict(rows[0], seed=0), *rows[1:]]):
            with self.assertRaises(ValueError):
                indexed(data)
        with self.assertRaisesRegex(ValueError, "Unknown panel"):
            plot(rows, "unseen")

    def test_recheck_overlap(self):
        rows = list(fixture())
        for key in ("together", "together_only_min", "together_only_max",
                    "together_negative_key", "together_negative_first", "excluded_min",
                    "excluded_max", "negative_key", "negative_first"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                value = 577 if key.startswith("negative_") else rows[0][key]+1
                indexed([dict(rows[0], **{key: value}), *rows[1:]])
