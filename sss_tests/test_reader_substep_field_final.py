"""Freeze the last P4 field panel against independently counted group intersections."""

import json
import unittest
from xml.etree import ElementTree as ET

from tools.residual.reader_substeps_field_chart import ROOT, render


# Strict at the endpoint, earlier pair, four-way intersection, last pair.
# Each line ends with strict supplied-loop and direct B then A groups.
EXPECTED = {
    7612: ((1057, 436, 426, 1052), (1035, 481, 471, 1025), 571, 0),
    7613: ((1072, 807, 807, 1072), (1054, 765, 762, 1049), 576, 0),
    7614: ((1072, 857, 856, 1071), (1045, 835, 824, 1042), 576, 0),
}


class FinalFieldChart(unittest.TestCase):
    def test_final_field_panels(self):
        report = render(49152)
        self.assertEqual(report, (ROOT / "p4-fields-49152.svg").read_text())
        chart = ET.fromstring(report)
        labels = [node.text for node in chart.iterfind(".//{*}text")]
        self.assertIn("FINAL CHECKPOINT    /    49,152 UPDATES", labels)
        self.assertNotIn("INTERIM", report)
        start = labels.index("Late ≥ 90%") + 1
        table, passed = [], 0
        answers = []
        lines = (ROOT / "p4-49152.jsonl").read_text().splitlines()
        self.assertEqual(len(lines), 3)
        for line, (seed, (fresh, replay, loop, direct)) in zip(lines, EXPECTED.items(), strict=True):
            entry = json.loads(line)
            self.assertEqual(entry["design"]["seed"], seed)
            scores = entry["rows"][-1]["scores"]
            self.assertIn(f"{fresh[-1]:,} retained", labels)
            table.append(str(seed))
            passes = []
            for values, panel, n, name in ((fresh, "fresh", 1072, "Fresh"),
                                           (replay, "validation", 1054, "Replay")):
                strict, early, all_four, late = values
                field = scores[panel]["selection"]["conflict"]
                self.assertEqual((field["membership"]["strict"], field["change"]["retained"]),
                                 (strict, late))
                gate = 10 * late >= 9 * n
                passes.append(gate)
                table.extend([name, f"{early:,}", f"{all_four:,}", f"{early-all_four:,}",
                              f"{late-all_four:,}", f"{late:,}", f"{late-early:+,}",
                              "Yes" if gate else "No"])
            passed += all(passes)
            answers.extend([f"Loop {loop} / 576", f"Direct {direct} / 576"])
        self.assertEqual(labels[start:start+len(table)], table)
        self.assertIn(f"{passed} of 3 readers retained at least 90% on both panels at 49,152.", report)
        self.assertEqual([label for label in labels if label.startswith(("Loop ", "Direct "))],
                         answers)
