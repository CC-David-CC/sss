"""Public aggregate checks for both readers, including negative controls."""

import csv
from io import StringIO
from pathlib import Path
import unittest
from xml.etree import ElementTree

from tools.residual.memory_million_plot import render

from tools.residual.memory_million import GRID, HEADER, validate

DATA = Path(__file__).resolve().parents[1]/"docs/residual/episodic-memory"


class MemoryCurves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefix = (DATA/"through100k.csv").read_text()
        cls.compact = (DATA/"compact1m.csv").read_text()

    def test_published_prefix_and_milestones(self):
        book = validate(self.compact, self.prefix)
        self.assertEqual(len(book), 2*len(GRID))
        for arch in ("packet", "sequence"):
            last = book[arch, 125000]
            self.assertEqual((last["fresh_live"], last["new_ops_live"]), ("128", "0"))

    def test_reject_inconsistent_counts(self):
        for step, key, wrong in (
            (12500, "fresh", "127"),
            (65536, "positions", "999999999"),
            (65536, "fresh_live", "0"),
            (81920, "ops_first", "33"),
            (98304, "ops_all_calls", "32"),
            (114688, "reader", "sequence"),
            (125000, "new_ops_live", "1"),
            (125000, "train_s", "nan"),
            (125000, "new_ops_invalid", "33"),
        ):
            rows = list(csv.DictReader(StringIO(self.compact)))
            row = next(r for r in rows if int(r["step"]) == step and r["reader"] == "packet")
            self.assertNotEqual(row[key], wrong)
            row[key] = wrong
            text = StringIO()
            writer = csv.DictWriter(text, HEADER)
            writer.writeheader()
            writer.writerows(rows)
            with self.subTest(step=step, key=key), self.assertRaises(ValueError):
                validate(text.getvalue(), self.prefix)

    def test_missing_reader(self):
        with self.assertRaises(ValueError):
            validate(self.compact.rsplit("\n", 2)[0], self.prefix)

    def test_published_sql_curve(self):
        text = (DATA/"sql1m.csv").read_text()
        book = validate(text, self.prefix)
        for arch in ("packet", "sequence"):
            row = book[arch, 125000]
            self.assertEqual((row["format"], row["examples"], row["fresh_live"], row["new_ops_live"]),
                             ("sql", "1000000", "128", "0"))
        chart = render(book)
        self.assertEqual(chart, (DATA/"sql1m.svg").read_text())
        root = ElementTree.fromstring(chart)
        self.assertEqual(len(root.findall(".//{*}circle")), 8*len(GRID))
        self.assertEqual(len(root.findall(".//{*}polyline")), 8)
