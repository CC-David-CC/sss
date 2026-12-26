import unittest

from sss.records import file_sha256
from tools.residual.reader_ba_chart import render as chart
from tools.residual.reader_ba_diagnostic import ROOT, anchors, render as csv
from tools.residual.reader_ba_long import controls_pass, load


class PairedContinuation(unittest.TestCase):
    def test_first_three_architecture_pairs(self):
        path = ROOT/"ba12288-6.jsonl"
        self.assertEqual(file_sha256(path), "8ec779245082ac8d5b7637e950ca4fb998794fc6d8224b9babf8bac804b95dd2")
        parent, retained = anchors()
        runs = load(path)
        self.assertEqual(chart(parent, runs), path.with_suffix(".svg").read_text())
        self.assertEqual(csv(runs, retained), path.with_suffix(".csv").read_bytes())
        self.assertEqual(len(runs), 6)
        self.assertTrue(all(map(controls_pass, runs)))
        for r in runs:
            self.assertEqual(sum(r["retention"]), 0)
            for row in r["rows"]:
                for panel in row["scores"].values():
                    for part in panel["cells"].values():
                        self.assertEqual(part["stages"][-1]["strict"], 0)
        v = [r["rows"][-1]["scores"]["validation"]["cells"] for r in runs]
        self.assertEqual([c["familiar"]["stages"][-1]["exact"] for c in v], [149, 159, 150, 167, 161, 206])
        self.assertEqual([c["omitted"]["stages"][-1]["exact"] for c in v], [46, 49, 49, 48, 48, 39])
        self.assertTrue(all(c["omitted"]["dependency"]["native"]["both"]["n"] == 0 for c in v))
