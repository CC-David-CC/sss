"""Reconstruct every withdrawal bar from held-out synthetic histories."""

import csv
from io import StringIO
import unittest
import xml.etree.ElementTree as ET

from sss_tests.test_reader_rehearse_timeline import fixture
from tools.residual.reader_rehearse_recovery import ARMS, CUT, NAMES, SEEDS, SPLITS, WINDOW, chart, history
from tools.residual.reader_rehearse_timeline import tables
from tools.residual.reader_substeps_lag_loss import csv_bytes

NS = "{http://www.w3.org/2000/svg}"


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = tables(fixture())["history"]
        cls.grid = {(r["seed"], r["arm"], r["panel"], r["metric"], r["offset"]): r
                    for r in cls.rows if r["anchor"] == CUT}

    def test_early_through_final_reading(self):
        self.assertEqual(tuple(t-CUT for t in WINDOW), (0, 1, 8, 16, 32, 128, 512, 1536, 3072))
        src = csv_bytes(self.rows).decode()
        for panel in SPLITS:
            for metric in NAMES:
                data = csv.DictReader(StringIO(src))
                root = ET.fromstring(chart(data, panel, metric))
                bars = [g for g in root.iter(NS+"g") if g.find(NS+"title") is not None]
                self.assertEqual(len(bars), 81)
                for i, bar in enumerate(bars):
                    s, a, t = SEEDS[i//27], ARMS[i//9 % 3], WINDOW[i % 9]
                    r = self.grid[s, a, panel, metric, t]
                    counts = [int(x.text) for x in bar.findall(NS+"text")]
                    self.assertEqual(counts, [r["correct"], r["protected"]])
                    parts = [int(x.get("width")) for x in bar.findall(NS+"rect")]
                    self.assertEqual(parts, [96, r["protected"], r["returned"], r["acquired"]])
                    self.assertEqual(sum(parts[1:]), counts[0])
                    self.assertIn(f"{s} ", bar.find(NS+"title").text)

    def test_corrupt_history(self):
        i = next(j for j, r in enumerate(self.rows) if r["anchor"] == CUT and r["offset"] == CUT+1)
        for field in ("first_pass", "first_loss", "baseline", "correct", "kept", "never", "shared",
                      "missing", "dropped", "gained", "lost", "elapsed"):
            corrupted = list(self.rows)
            corrupted[i] = dict(corrupted[i])
            corrupted[i][field] = (corrupted[i][field]+1) % 97
            with self.subTest(field=field), self.assertRaises(ValueError):
                history(corrupted)
        for rows in (self.rows[1:], self.rows + [self.rows[i]]):
            with self.assertRaises(ValueError):
                history(rows)

    def test_invalid_selector(self):
        for panel, mode in (("train", "strict"), ("fresh", "all")):
            with self.assertRaises(ValueError):
                chart([], panel, mode)
