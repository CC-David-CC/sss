import unittest
from xml.etree import ElementTree as ET

from tools.residual.reader_substeps_value_cost import ARCHES, ARMS, SEEDS, STEPS, chart, points, report


class ValueCost(unittest.TestCase):
    def test_adjacent_retention_only(self):
        rows = []
        for i, step in enumerate(STEPS):
            cell = dict(membership=dict(n=1152, strict=2*i), change=dict(retained=max(i-1, 0)),
                        stages=[dict(exact=500)])
            scores = {p: dict(fields={"26": cell}) for p in ("fresh", "validation", "practice")}
            rows.append(dict(step=step, scores=scores, train_s=10*i, elapsed=20*i))
        self.assertEqual(points(rows), [(10*i, i-1) for i in range(1, 12)])
        with self.assertRaises(ValueError):
            points(rows[1:])
        with self.assertRaises(ValueError):
            points(rows[:-1]+[dict(rows[-1], train_s=100)])
        cell["change"]["retained"] = 21
        with self.assertRaises(ValueError):
            points(rows)
        cell["change"].update(retained=10, lost=10, gained=12)
        series = {(a, s, arm): rows for a in ARCHES for s in SEEDS for arm in ARMS}
        self.assertEqual(report(series).count("|10|22|10|10|12|110.00|0.091|"), 18)
        svg = ET.fromstring(chart(series))
        lines = svg.findall(".//{*}polyline")[3:]
        self.assertEqual(len(lines), 18)
        for line in lines:
            self.assertEqual(len(line.get("points").split()), 11)
        ticks = [float(t.get("x")) for t in svg.findall(".//{*}text") if t.get("y") == "368"]
        self.assertEqual(len(ticks), 21)
        self.assertGreaterEqual(min(b-a for a, b in zip(ticks, ticks[1:])), 50)


class MeasuredFirstBlock(unittest.TestCase):
    def test_chart_inputs_and_report(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_fields import ROOT
        from tools.residual.reader_substeps_interleaved import report as tasks
        from tools.residual.reader_substeps_control_pairs import report as controls
        from tools.residual.reader_substeps_curricula import report as comparison
        from tools.residual.reader_substeps_value_cost import curves

        for seed, pin in zip(SEEDS, (
            "f8926efc487921bca45f0cd1880ee1620a1080bc092836e2d8e5ea1e8e022d2c",
            "3cfe7deba7cc69be625219088e15e5e3e76eb81b8f7977b4f57171fa9892c2ff",
            "c289c4dba03813e72001027eadb8c1218ad8ff827744bb7e6f0df33c76194aa3",
        ), strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-sequence-interleaved-12288.json"), pin)
        series = curves()
        svg = ROOT/"value-cost.svg"
        self.assertEqual(file_sha256(svg), "08efe2af4fceac4c7cc74d3de4de54fe3c718fa35a75c2bf01a05a2312fd85b7")
        self.assertEqual(chart(series), svg.read_text())
        body = (ROOT/"INTERLEAVED-PAIR.md").read_text()
        self.assertIn(report(series), body)
        self.assertIn(comparison("sequence", "interleaved", 12288)["paths"], body)
        for key, part in tasks("sequence").items():
            if key != "exposure":
                self.assertIn(part, body)
        for part in controls("interleaved", 12288).values():
            self.assertIn(part, body)
