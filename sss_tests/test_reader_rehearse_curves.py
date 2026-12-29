"""Check each small multiple against matched values, including zero and full success."""

import csv
from io import StringIO
from random import Random
import unittest
import xml.etree.ElementTree as ET

from tools.residual.reader_rehearse_curves import (
    ARMLABEL, ARMS, CUT, END, GRID, SEEDS, SPLITS, START, STYLES, TIMES, chart, curves,
)
from tools.residual.reader_substeps_lag_loss import csv_bytes

NS = "{http://www.w3.org/2000/svg}"


def synthetic():
    rng = Random(37)
    practice, series, expected = [], [], {}
    for seed in SEEDS:
        for arm in ARMS:
            for t in TIMES:
                ids = dict(seed=seed, arm=arm, step=START+t, offset=t)
                a, b, c = [rng.randrange(97) for _ in range(3)]
                hits = (a+b+c, rng.randrange(289), rng.randrange(289))
                expected["familiar", None, seed, arm, t] = hits
                practice.append(dict(ids, n=288, AA=a, AB=b, BB=c, practice=hits[0], fresh=hits[1],
                                     validation=hits[2], regular=int(t in GRID)))
                for panel in SPLITS:
                    both = 0 if t == 0 else 96 if t == END else rng.randrange(97)
                    left = rng.randrange(97-both)
                    right = rng.randrange(97-both-left)
                    missed = 96-left-right-both
                    strict, exact = rng.randrange(1+both), rng.randrange(97)
                    groups = rng.randrange(1+exact)
                    series.append(dict(ids, panel=panel, n=96, b_returned=left+both, true_a=right+both,
                                       path=both, strict=strict, b_only_failed=right,
                                       a_only_failed=left, both_failed=missed, BA=exact, BA_strict=groups))
                    expected["calls", panel, seed, arm, t] = (both+left, both+right, both)
                    expected["transfer", panel, seed, arm, t] = (exact, groups, strict)
    return practice, series, expected


class Charts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.practice, cls.series, cls.expected = synthetic()

    def test_all_points_and_axis(self):
        for style in STYLES:
            source = self.practice if style == "familiar" else self.series
            for panel in ((None,) if style == "familiar" else SPLITS):
                encoded = csv.DictReader(StringIO(csv_bytes(source).decode()))
                svg = chart(encoded, style, panel)
                self.assertEqual(chart(reversed(source), style, panel), svg)
                root = ET.fromstring(svg)
                self.assertIsNotNone(root.find(NS+"desc"))
                self.assertIsNotNone(root.find(NS+"title"))
                total = 288 if panel is None else 96
                paths = list(root.iter(NS+"polyline"))
                self.assertEqual(len(paths), 27)
                self.assertEqual(len(list(root.iter(NS+"title"))), 271)
                for j, path in enumerate(paths):
                    seed, arm = SEEDS[(j//3) % 3], ARMS[j//9]
                    left, bottom = 28+((j//3) % 3)*426+54, 177+(j//9)*249+168
                    pts = [tuple(map(float, pair.split(","))) for pair in path.get("points").split()]
                    for i, ((x, y), t) in enumerate(zip(pts, GRID, strict=True)):
                        v = self.expected[style, panel, seed, arm, t][j % 3]
                        self.assertEqual(x, left+37*i)
                        self.assertAlmostEqual((bottom-y)*total/116, v, delta=.013)
                        self.assertIn(f"{seed} {ARMLABEL[arm]}, +{t:,}.", svg)

    def test_broken_clocks_and_missing_exposures(self):
        for k, v in (("step", 5), ("regular", 0), ("practice", 500), ("AA", -1), ("n", 96)):
            with self.subTest(k=k), self.assertRaises(ValueError):
                curves([dict(self.practice[0], **{k: v}), *self.practice[1:]], "familiar", None)
        for k, v in (("panel", "held_out"), ("b_returned", -1), ("n", True),
                     ("true_a", "03"), ("path", 97), ("BA_strict", 97), ("both_failed", -3)):
            with self.subTest(k=k), self.assertRaises(ValueError):
                curves([dict(self.series[0], **{k: v}), *self.series[1:]], "calls", "fresh")
        for subset in (self.series[1:], self.series+[self.series[0]],
                       [v for v in self.series if v["offset"] != CUT+1]):
            with self.assertRaises(ValueError):
                curves(subset, "transfer", "fresh")

    def test_reject_wrong_selectors(self):
        for style, panel in (("calls", None), ("familiar", "fresh"), ("transfer", "all"), ("test", "fresh")):
            with self.assertRaises(ValueError):
                chart([], style, panel)
