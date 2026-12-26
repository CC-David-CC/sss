from copy import deepcopy
import unittest

from tools.residual.reader_ba_diagnostic import ROOT, UNKNOWN, anchors, describe, locations, render, rows


class ObservedReads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs, cls.retained = anchors()

    def test_published_grid(self):
        raw = render(self.runs, self.retained)
        self.assertEqual(raw, (ROOT/"ba2304.csv").read_bytes())
        self.assertEqual(len(raw.splitlines()), 673)
        last = [v for v in rows(self.runs, self.retained) if v["step"] == 2304
                and v["split"] == "validation" and v["program"] == "omitted"]
        self.assertEqual(len(last), 24)
        self.assertEqual(sum(v["one_step_90"] == "pass" for v in last), 8)
        for row in last:
            self.assertEqual((row["stop"], row["solver_strict"]), (576, 576))
            for k in ("constant", "blind", "shifted"):
                self.assertEqual(row[k+"_strict"], 0)
            self.assertEqual(row["native_trace_overlap"], UNKNOWN)
            self.assertEqual(row["architecture_answer_overlap"], UNKNOWN)
            for path in ("native", "trace"):
                self.assertEqual(sum(row[path+"_"+k] for k in ("both", "first_only", "second_only", "neither")), 576)
                self.assertEqual(row[path+"_exact_second_only"], UNKNOWN)
                self.assertEqual(row[path+"_exact_neither"], UNKNOWN)
                self.assertEqual(sum(row[path+"_exact_"+k] for k in ("first_miss", "first_only", "both")),
                                 row["exact"])

    def test_trace_stage_and_impossible_path(self):
        run, = (r for r in self.runs if r["design"]["seed"] == 7614 and r["design"]["cell"] == "packet_trace")
        part = deepcopy(run["rows"][-1]["scores"]["validation"]["cells"]["omitted"])
        r = describe(part)
        self.assertEqual([r[k] for k in ("native_first", "native_second", "native_both", "native_exact_both",
                                        "trace_first", "trace_second", "exact", "stop", "key_flips", "order_flips")],
                         [41, 42, 7, 1, 554, 0, 40, 576, 300, 127])
        part["dependency"]["native"]["both"]["n"] += 1
        with self.assertRaisesRegex(ValueError, "path"):
            locations(part, "native")

    def test_no_unpaired_table_or_different_order(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            render(self.runs[:3], self.retained)
        mismatch = deepcopy(self.runs[:6])
        mismatch[3]["design"]["order"] = "changed"
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            render(mismatch, self.retained)

    def test_report_matches_metrics(self):
        import csv

        body = (ROOT/"BA-DIAGNOSTIC.md").read_text()
        with (ROOT/"ba2304.csv").open() as f:
            last = [r for r in csv.DictReader(f) if r["step"] == "2304" and r["split"] == "validation"]
        checked = 0
        for r in last:
            fields = [r["seed"]]
            if r["program"] == "omitted":
                fields.append(r["signal"].title())
            elif r["signal"] != "both":
                continue
            fields.append(r["architecture"].title())
            for path in ("native", "trace"):
                fields.append("/".join(r[path+"_"+k] for k in ("first", "second", "both", "exact_both")))
            fields.append(r["exact"])
            for edit in ("key", "order"):
                fields.append(r[edit+"_both"]+"/"+r[edit+"_flips"])
            self.assertIn("|"+"|".join(fields)+"|", body.splitlines())
            checked += 1
        self.assertEqual(checked, 30)
