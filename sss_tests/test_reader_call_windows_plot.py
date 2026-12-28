from itertools import product
import unittest
import xml.etree.ElementTree as ET

from tools.residual.reader_call_windows_plot import ARCHES, ENDPOINTS, SCHEDULES, SEEDS, SIZES, plot


def fixture():
    for arch, seed, schedule, panel, prompt, t in product(ARCHES, SEEDS, SCHEDULES, SIZES,
                                                       ("26", "30"), ENDPOINTS[1:]):
        n = SIZES[panel]
        values = dict(a=29, b=31, both=18, neither=n-42, strict=6)
        metrics = {prefix+"_"+k: v for prefix in ("before", "after") for k, v in values.items()}
        yield dict(arch=arch, seed=seed, schedule=schedule, panel=panel, prompt=prompt,
                   earlier=t-12288, later=t, n=n, path_kept=2, **metrics)


class WindowChart(unittest.TestCase):
    def test_each_panel(self):
        for panel in ("fresh", "validation"):
            body = plot(fixture(), panel)
            root = ET.fromstring(body)
            ns = "{http://www.w3.org/2000/svg}"
            self.assertEqual(len(list(root.iter(ns+"circle"))), 72)
            self.assertIn(panel.capitalize()+" tables", body)
            self.assertEqual(body.count("2 / 576"), 6)
            self.assertEqual(body, plot(reversed(list(fixture())), panel))

    def test_missing_unplotted_row(self):
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            plot(list(fixture())[1:], "fresh")

    def test_changing_same_reading(self):
        records = list(fixture())
        records[0].update(after_a=30, after_neither=records[0]["n"]-43)
        with self.assertRaisesRegex(ValueError, "Disagreeing"):
            plot(records, "validation")

    def test_duplicate_or_impossible(self):
        rows = list(fixture())
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            plot(rows+[rows[0]], "fresh")
        rows[0].update(path_kept=7)
        with self.assertRaisesRegex(ValueError, "retention"):
            plot(rows, "fresh")
