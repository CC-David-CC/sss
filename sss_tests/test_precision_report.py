import csv
import unittest
from pathlib import Path
from xml.etree import ElementTree
from sss.suites.ascii_school.precision_chart import render
from sss.suites.ascii_school.precision_report import check, MODES
from sss.suites.ascii_school import SKILLS


class Report(unittest.TestCase):
    def test_reject_unmatched(self):
        trial = dict(
            candidate="x",
            rounds=[
                dict(
                    candidate="x",
                    round=i,
                    peak=10,
                    selection="s",
                    tokens=i,
                    fresh_panel="f",
                    familiar_panel="m",
                    exact=0,
                    fresh=0,
                    familiar=0,
                    skills=dict.fromkeys(SKILLS, 0),
                    fresh_skills=dict.fromkeys(SKILLS, 0),
                    familiar_skills=dict.fromkeys(SKILLS, 0),
                )
                for i in range(257, 273)
            ],
        )
        import copy

        doc = dict(end=272, modes={m: copy.deepcopy(trial) for m in MODES})
        mem = {
            m: dict(
                candidate="x",
                peak_allocated_bytes=10,
                master_bytes=int(m == "q4-master"),
                codes_bytes=int(m.startswith("q4-")),
            )
            for m in MODES
        }
        check(doc, mem)
        doc["modes"]["q4-direct"]["rounds"][2]["selection"] = "different"
        with self.assertRaises(ValueError):
            check(doc, mem)

    def test_published(self):
        folder = Path(__file__).resolve().parents[1] / "docs/benchmarks/q4-study"
        svg = render(folder)
        ElementTree.fromstring(svg)
        self.assertEqual(svg, (folder / "comparison.svg").read_text())
        for name, n in [
            ("summary", 12),
            ("rounds", 192),
            ("skills", 4032),
            ("memory", 12),
        ]:
            with (folder / (name + ".csv")).open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), n)
