"""Synthetic masks cover full, unfinished and inconsistent displays."""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from xml.etree.ElementTree import fromstring

from sss_tests.test_field_report import fixture
from tools.residual import field_plot as chart, field_report as report


def sample(size):
    return report.tables([fixture(i) for i in range(size)])


class FieldPlot(unittest.TestCase):
    def test_same_total_different_histories(self):
        tables = sample(1)
        free = tables["live"]
        for row in free[-3:]:
            row["exact_strict"] = 16
        free[-3]["retained"] = 16
        free[-2]["retained"] = free[-1]["retained"] = 8
        free[-1]["kept_both"] = 4
        result, = chart.panels(tables).values()
        self.assertEqual(result[2], 4)
        doc = fromstring(chart.render(tables))
        labels = [x.text for x in doc.findall(".//{*}text")]
        pending, = [x for x in labels if x.startswith("Awaiting measurements")]
        self.assertEqual(pending.count(","), 4)
        self.assertNotIn("packet together", pending)
        self.assertLess(int(doc.get("height")), 550)
        self.assertEqual(labels.count("4"), 1)

    def test_measured_order_display_order_and_series(self):
        tables = sample(6)
        a = chart.render(tables)
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name, rows in tables.items():
                (folder/f"field-{name}.csv").write_text(report.csv_text(rows))
            self.assertEqual(chart.render(chart.load(folder)), a)
        doc = fromstring(a)
        self.assertEqual(len(doc.findall(".//{*}polyline")), 12)
        self.assertEqual(len(doc.findall(".//{*}title")), 1+6*(len(report.STEPS)+len(report.LIVE)))
        self.assertNotIn("Awaiting measurements", a)
        self.assertIn("6 of 6 runs", a)

    def test_bad_counters_and_missing_cells(self):
        data = sample(2)
        for name, index, key, wrong in (("transfer", 2, "condition", "changed"),
                                        ("curve", 0, "reader", "sequence"),
                                        ("live", 1, "update", 12),
                                        ("live", -1, "kept_both", 31),
                                        ("live", 0, "retained", 2),
                                        ("live", -2, "kept_both", 2),
                                        ("curve", -2, "prefix_path", True),
                                        ("transfer", 1, "exact_strict", "3.5"),
                                        ("live", 4, "exact_strict", -1)):
            table = deepcopy(data)
            table[name][index][key] = wrong
            with self.subTest(name=name, index=index), self.assertRaises(ValueError):
                chart.render(table)
        for name in ("curve", "live", "transfer"):
            table = deepcopy(data)
            table[name].pop()
            with self.assertRaises(ValueError):
                chart.render(table)
