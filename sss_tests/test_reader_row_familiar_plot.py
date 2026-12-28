"""Keep the figure tied to the same pairs as the interval table."""

from copy import deepcopy
from itertools import product
import unittest
from xml.etree import ElementTree

from tools.residual.reader_row_familiar_plot import ARMS, SEEDS, SIZES, STEP, graphic


def fixture():
    return [
        dict(panel=panel, arm=arm, seed=seed, earlier=172032-STEP, later=172032,
             before_total=3*n//2, after_total=3*n//2, strict_kept=seed-7612,
             familiar_both_min=i+10, familiar_both_max=i+99)
        for i, (seed, arm, (panel, n)) in enumerate(product(SEEDS, ARMS, SIZES.items()))
    ]


class Figure(unittest.TestCase):
    def test_all_ranges(self):
        rows = fixture()
        svg = ElementTree.fromstring(graphic(rows, 172032))
        ns = "{http://www.w3.org/2000/svg}"
        groups = svg.findall(ns+"g")
        self.assertEqual(len(groups), 18)
        for row in rows:
            name, seed, arm = row["panel"], row["seed"], row["arm"]
            if name == "practice":
                continue
            a, b, c = [row[k] for k in ("strict_kept", "familiar_both_min", "familiar_both_max")]
            label = f"{name}, {seed}, {arm}. All six {a}. Without BA {b} to {c}."
            g, = [g for g in groups if g.find(ns+"title").text == label]
            bars = g.findall(ns+"rect")
            self.assertEqual(len(bars), 4)
            for bar, amount in zip(bars, (a, b-a, c-b, 1728-c), strict=True):
                self.assertAlmostEqual(float(bar.attrib["width"]), amount*438/1728, delta=.006)

    def test_reject_missing_duplicate_or_mismatched_rows(self):
        rows = fixture()
        for invalid in [rows[:-1], rows+[rows[0]]]:
            with self.assertRaises(ValueError):
                graphic(invalid, 172032)
        for key, value in (("after_total", 1), ("earlier", 1), ("strict_kept", -1),
                           ("familiar_both_min", 200), ("familiar_both_max", 3000)):
            bad = deepcopy(rows)
            bad[-1][key] = value
            with self.assertRaises(ValueError):
                graphic(bad, 172032)
