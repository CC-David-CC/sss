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

    def test_next_three_architecture_pairs(self):
        from hashlib import sha256
        from tools.residual.reader_ba_diagnostic import describe

        prefix = ROOT/"ba12288-6.jsonl"
        path = ROOT/"ba12288-rotation4.jsonl"
        combined = prefix.read_bytes()+path.read_bytes()
        self.assertEqual(sha256(combined).hexdigest(), "41d8cca7e012ab763e222aad4e638090712525bbefc05c88e43038f45d956b78")
        parent, retained = anchors()
        runs = load(path)
        self.assertEqual(chart(parent, load(prefix)+runs), path.with_suffix(".svg").read_text())
        self.assertEqual(csv(runs, retained), path.with_suffix(".csv").read_bytes())
        self.assertEqual(len(runs), 6)
        self.assertTrue(all(map(controls_pass, runs)))
        lines = (ROOT/"BA12288-4.md").read_text().splitlines()
        successes = []
        for r in runs:
            d = r["design"]
            arch, signal = d["cell"].split("_")
            self.assertEqual(sum(r["retention"]), 0)
            for row in r["rows"]:
                for split, panel in row["scores"].items():
                    for group, part in panel["cells"].items():
                        count = part["stages"][-1]["strict"]
                        if count:
                            successes.append((d["cell"], row["step"], split, group, count))
            final = r["rows"][-1]["scores"]
            counts = [str(final[s]["cells"][k]["stages"][-1]["exact"])
                      for s in ("practice", "validation") for k in ("familiar", "omitted")]
            name = str(d["seed"])
            self.assertIn("|"+"|".join([name+" "+signal.title(), arch.title(), *counts])+"|", lines)
            x = describe(final["validation"]["cells"]["omitted"])
            self.assertEqual(x["stop"], 576)
            locations = ["/".join(str(x[a+"_"+b]) for b in ("first", "second", "both", "exact_both"))
                         for a in ("native", "trace")]
            edits = ["/".join(str(x[a+"_"+b]) for b in ("both", "flips")) for a in ("key", "order")]
            self.assertIn("|"+"|".join([name, arch.title(), *locations, *edits])+"|", lines)
        self.assertEqual(successes, [("packet_trace", 2592, "practice", "familiar", 1)])
        self.assertEqual(runs[0]["rows"][2]["scores"]["practice"]["cells"]["familiar"]["change"]["lost"], 1)
        self.assertEqual(runs[4]["design"]["cell"], "sequence_both")
        for row in runs[4]["rows"]:
            s = row["scores"]["validation"]["cells"]["omitted"]["stages"]
            values = [s[1]["native"][0], s[1]["helper"][0], s[2]["native"][1], s[2]["helper"][1],
                      s[2]["native"][0], s[-1]["exact"]]
            self.assertIn(f"|{row['step']:,}|"+"|".join(map(str, values))+"|", lines)
        self.assertEqual(s[-1]["native"][1], 40)
