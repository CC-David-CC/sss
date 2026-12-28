from itertools import product
import unittest
from xml.etree import ElementTree

from tools.residual.reader_call_persistence_plot import ARCHES, METHODS, SEEDS, SPLITS, plot


def fixture():
    for seed, arch, split, method in product(SEEDS, ARCHES, SPLITS, METHODS):
        a = dict(native=0, **{"26_free": 519, "30_free": 1})[method]
        yield dict(seed=seed, arch=arch, panel=split, method=method, family="omitted",
                   n=576, threshold=519, anchor=a, middle=576, end=a, first_kept=a, first_lost=0,
                   first_gained=576-a, last_kept=a, last_lost=576-a, last_gained=0,
                   all_min=max(0, 2*a-576), all_max=a, first_pass=int(a >= 519),
                   last_pass=int(a >= 519), all_confirmed=0)


class PersistencePlot(unittest.TestCase):
    def test_both_intervals(self):
        rows = list(fixture())
        for split in SPLITS:
            result = plot(rows, split)
            self.assertIn(split.capitalize()+" tables", ElementTree.fromstring(result).find("{*}desc").text)
            self.assertEqual(result, plot(reversed(rows), split))
            self.assertEqual(result.count(">462–519</text>"), 6)

    def test_incomplete(self):
        rows = list(fixture())
        for bad in (rows[:-1], rows+rows[:1]):
            with self.assertRaises(ValueError):
                plot(bad, "fresh")
        with self.assertRaises(ValueError):
            plot(rows, "practice")

    def test_changed_values(self):
        rows = list(fixture())
        for k in ("threshold", "n", "first_kept", "middle", "all_min", "last_pass", "all_confirmed"):
            with self.assertRaises(ValueError):
                plot([dict(rows[0], **{k: rows[0][k]+1})]+rows[1:], "validation")
