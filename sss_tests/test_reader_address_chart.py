import json
from pathlib import Path
import unittest
from xml.etree import ElementTree

from sss.records import file_sha256
from tools.residual.reader_address_chart import render, series


class LearningCurves(unittest.TestCase):
    def test_paired_curves(self):
        d = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        files = [d/"address1.jsonl", *(d/f"rotation{i}.jsonl" for i in range(2, 11))]
        runs = [json.loads(line) for path in files for line in path.read_bytes().splitlines()]
        selected = sorted((r for r in runs if r["design"]["cell"] == "packet_route"),
                          key=lambda r: r["design"]["seed"])
        self.assertEqual([series(r)[2][2]*1152 for r in selected], [1152, 1140, 1138])
        self.assertEqual([series(r)[-1][-1]*1152 for r in selected], [0, 1088, 1102])
        self.assertEqual(sum(sum(r["retention"]) for r in runs), 2190)
        chart = d/"address.svg"
        self.assertEqual(file_sha256(chart), "6ef503e43deb39a7eb2fcd0c1153f0aafd6be006ae4fdc3e48a586f8fe2d44f3")
        self.assertEqual(render(runs), chart.read_text())
        tree = ElementTree.parse(chart)
        self.assertEqual(len(tree.findall(".//{*}circle")), 81)
        self.assertEqual(len(tree.findall(".//{*}polyline")), 12)
