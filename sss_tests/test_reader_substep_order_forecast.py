"""A heatmap should count all ten main contrasts and keep ties in the denominator."""

from collections import Counter
from copy import deepcopy
from unittest import TestCase
from xml.etree import ElementTree

from tools.residual.reader_substeps_order_forecast import KEY, SIGNALS, chart, matrices
from tools.residual.reader_substeps_order_grid import cohort, join
from tools.residual.reader_substeps_order_windows import build
from .test_reader_substep_order_grid import fixture


class Rotations(TestCase):
    @classmethod
    def setUpClass(cls):
        initial = cohort("packet", "staged", 49152)
        cls.data = build(join(initial, fixture(initial, 49152), 49152))

    def test_display(self):
        for panel in ("fresh", "validation"):
            for metric in ("original", "strict"):
                root = ElementTree.fromstring(chart(self.data, panel, metric))
                names = [n.text for n in root.iter("{http://www.w3.org/2000/svg}text")]
                self.assertEqual(names.count("0/0/10"), 10)
                self.assertEqual(names.count("0/0/5"), 10)
                self.assertEqual(names.count("="), 150)
                self.assertEqual(names.count("1 → 2"), 5)
                colors = Counter(n.get("fill") for n in root.iter("{http://www.w3.org/2000/svg}rect"))
                self.assertEqual(colors[KEY["both_tie"][0]], 151)

    def test_short_or_repeated(self):
        for change in ("extra", "short"):
            item = deepcopy(self.data)
            if change == "extra":
                item["directions"].append(item["directions"][0])
            else:
                item["directions"].pop(0)
            with self.assertRaises(ValueError):
                matrices(item, "fresh", "original")

    def test_meaning_of_direction(self):
        item = deepcopy(self.data)
        for rec in item["directions"][:5]:
            rec.update(predicted=1, observed=-1, verdict="disagrees", final_gap=-20)
        order, table = matrices(item, "fresh", "original")
        self.assertEqual(order[0], (7612, 7612, 0, 1))
        self.assertEqual(table[order[0], "familiar"][2],
                         {k: (1, "disagrees") for k in SIGNALS})
        item["directions"][0]["verdict"] = "agrees"
        with self.assertRaises(ValueError):
            matrices(item, "fresh", "original")
