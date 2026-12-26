import csv
from hashlib import sha256
from io import StringIO
import unittest

from tools.residual.reader_ba_diagnostic import ROOT, UNKNOWN
from tools.residual.reader_ba_symbols import FIRST, SECOND, endpoint, limits, partition, snapshot, summaries


class SavedSymbols(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohort = snapshot()
        cls.rows = list(summaries(cls.cohort))

    def test_audited_snapshot(self):
        self.assertEqual(len(self.rows), 42*2*2*13)
        plan = (ROOT.parent/"BA-SYMBOLS.md").read_text()
        for pin in (FIRST, SECOND):
            self.assertIn(pin, plan)
        out = StringIO()
        writer = csv.DictWriter(out, fieldnames=list(self.rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(self.rows)
        pin = sha256(out.getvalue().encode()).hexdigest()
        self.assertEqual(pin, "2b3a76ae8545b832ffa4e745fd4c0e60003c9a27a0c1b50f9c86db9482fe8e3b")
        self.assertIn(pin, plan)
        for step, runs in self.cohort.items():
            for r in runs:
                d = r["design"]
                self.assertIs(endpoint(self.cohort, d["seed"], d["cell"], step), r)
        for step in (15360, 18432, 21504, 36864):
            with self.assertRaisesRegex(ValueError, "Outside"):
                endpoint(self.cohort, 7613, "sequence_both", step)
        with self.assertRaisesRegex(ValueError, "Outside"):
            endpoint(self.cohort, 7613, "packet_answer", 24576)

    def test_known_and_unknown(self):
        report = (ROOT.parent/"BA-SYMBOLS.md").read_text().splitlines()
        unresolved = set()
        for r in self.rows:
            if r["layer"] != "8":
                continue
            missing = r["symbol_max"]-r["both"]
            self.assertEqual(r["both"]+r["stop_only"]+missing, r["n"])
            self.assertEqual(r["neither"], r["symbol_only"])
            if missing:
                self.assertEqual(r["neither"], UNKNOWN)
                unresolved.add((r["step"], r["cell"], r["split"], r["group"], missing))
            else:
                self.assertEqual(r["neither"], 0)
            if r["seed"] == 7613 and r["cell"].endswith("_both") and r["split"] == "validation":
                reader = r["cell"].split("_")[0].title()
                group = "BA" if r["group"] == "omitted" else "Familiar"
                hits = [str(r[k]) for k in ("both", "stop_only", "symbol_only", "neither")]
                edits = [str(r[k+"_symbol_flips"]) for k in ("key", "first", "second", "alternative", "order")]
                self.assertIn(f"|{r['step']:,}|{reader}|{group}|"+"|".join(hits+edits)+"|", report)
        self.assertEqual(unresolved, {(12288, "sequence_shift", "validation", "familiar", 1),
                                      (24576, "sequence_trace", "validation", "familiar", 1),
                                      (24576, "sequence_shift", "practice", "familiar", 1),
                                      (24576, "sequence_both", "practice", "omitted", 598),
                                      (24576, "sequence_both", "validation", "omitted", 455)})

    def test_partial_identification(self):
        run = endpoint(self.cohort, 7613, "sequence_both", 24576)
        for row, missing, valid_flips in ((run["rows"][1], 576, [0]*3), (run["rows"][-1], 455, [119, 119, 118])):
            cells = row["scores"]["validation"]["cells"]
            f, b = [cells[k]["stages"][-1] for k in ("familiar", "omitted")]
            for group, n in (("familiar", 1728), ("omitted", 576)):
                r = limits(f, b, group)
                self.assertEqual(r["first_both_stops"], n-missing)
                self.assertEqual(r["first_symbol_flips"], UNKNOWN)
                self.assertEqual(r["order_symbol_flips"], UNKNOWN)
            self.assertEqual([r[e+"_flips_both_stops"] for e in ("first", "second", "alternative")], valid_flips)
            with self.assertRaisesRegex(ValueError, "flip count"):
                limits(f, dict(b, edits=dict(b["edits"], first={"flips": missing-1})), "omitted")
        self.assertEqual((r["symbol_min"], r["symbol_max"]), (3, 458))
        with self.assertRaisesRegex(ValueError, "intersection"):
            partition(dict(b, stop=2))
