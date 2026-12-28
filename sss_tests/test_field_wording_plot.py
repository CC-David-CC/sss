"""Generate every chart cell from artificial counts. No study data or model required."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from sss.records import file_sha256
from sss_tests.test_field_wording_report import measurement
from tools.residual import field_wording_plot as plot
from tools.residual import field_wording_report as report


def example(folder):
    sources = []
    for i in range(len(report.ORDER)):
        a, b = measurement(i)
        raw, result = folder / f"base{i}", folder / f"frozen{i}"
        raw.write_text(json.dumps(a))
        b["receipt"] = file_sha256(raw)
        result.write_text(json.dumps(b))
        sources.append((raw, result, file_sha256(result)))
    return report.tables(sources)


class Plot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = TemporaryDirectory()
        cls.addClassCleanup(d.cleanup)
        cls.root = Path(d.name)
        cls.example = example(cls.root)

    def write(self, data):
        for k, rows in data.items():
            (self.root / f"wording-{k}.csv").write_text(report.csv_text(rows))

    def test_layout(self):
        self.write(self.example)
        cells = plot.load(self.root)
        self.assertEqual(len(cells), 60)
        self.assertEqual(set(cells.values()), {(32, 32, 32)})
        # Distinct counts reveal accidental row, column or stage swaps.
        want = []
        for j, endpoint in enumerate(plot.READERS):
            for i, prompt in enumerate(report.PANELS):
                cells[endpoint, prompt] = tuple((k * 7 + 5 * i + j) % 33 for k in range(3))
        for stage in range(3):
            for prompt in report.PANELS:
                for endpoint in plot.READERS:
                    want.append(cells[endpoint, prompt][stage])
        svg = ElementTree.fromstring(plot.render(cells))
        numbers = [int(x.text) for x in svg.iter("{http://www.w3.org/2000/svg}text") if x.text.isdigit()]
        self.assertEqual(numbers, [0, 8, 16, 24, 32, *want])

    def test_invalid_margins_and_controls(self):
        for k, change in (("panels", dict(original=16)), ("changes", dict(lost=1)),
                          ("isolated", dict(identifier_items=127)), ("panels", dict(histories=31)),
                          ("changes", dict(extra=0)), ("isolated", dict(early_items=-1))):
            with self.subTest(table=k, change=change):
                copy = deepcopy(self.example)
                copy[k][0].update(change)
                with self.assertRaises(ValueError):
                    self.write(copy)
                    plot.load(self.root)
        for role, key in (("hidden_id", "identifier"), ("hidden_field", "field_token")):
            copy = deepcopy(self.example)
            row = next(r for r in copy["isolated"] if r["decision"] == role)
            row[key + "_items"] = 65
            if role == "hidden_id":
                row["call_items"] = 65
            self.write(copy)
            with self.assertRaisesRegex(ValueError, "hidden"):
                plot.load(self.root)

    def test_inconsistent_intersections(self):
        # Two sets of 31 successes can have 30 in common, but that overlap
        # cannot shrink when no history fails under the value change.
        copy = deepcopy(self.example)
        for row in copy["panels"]:
            row.update(original=31, edited=31, both=31, neither=1)
        for row in copy["changes"]:
            row.update(both=31, neither=1)
        copy["changes"][-1].update(both=30, lost=1, gained=1, neither=0)
        self.write(copy)
        with self.assertRaisesRegex(ValueError, "paired loss"):
            plot.load(self.root)

    def test_census(self):
        for name in plot.TABLES:
            for repeat in (True, False):
                copy = deepcopy(self.example)
                copy[name].pop()
                if repeat:
                    copy[name].append(copy[name][0])
                self.write(copy)
                with self.subTest(table=name, repeated=repeat), self.assertRaises(ValueError):
                    plot.load(self.root)
