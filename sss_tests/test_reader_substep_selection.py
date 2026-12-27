import unittest

from tools.residual.reader_substeps_selection import partition, report


class FieldPartition(unittest.TestCase):
    @staticmethod
    def panel():
        def field(exact, strict):
            return dict(stages=[dict(exact=exact)], membership=dict(strict=strict))

        return dict(fields={"29": field(7, 4), "30": field(8, 6)},
                    selection=dict(conflict=dict(n=8, both=4, membership=dict(strict=1)),
                                   coincide=dict(n=2, both=2, membership=dict(strict=1))))

    def test_intersection_requires_both_strata(self):
        self.assertEqual(partition(self.panel(), 10, False), (6, 1, 2, 1))
        self.assertEqual(partition(self.panel(), 10, True), (2, 2, 4, 2))

    def test_impossible_joint_counts(self):
        panel = self.panel()
        with self.assertRaisesRegex(ValueError, "denominator"):
            partition(panel, 8, False)
        panel["selection"]["conflict"]["both"] = 2
        with self.assertRaisesRegex(ValueError, "intersection"):
            partition(panel, 10, False)
        panel["selection"]["conflict"]["membership"]["strict"] = 4
        with self.assertRaisesRegex(ValueError, "intersection"):
            partition(panel, 10, True)

    def test_partial_experiment_cannot_stand_in_for_all_pairs(self):
        with self.assertRaisesRegex(ValueError, "Missing cohort"):
            report({"packet": {}})


class SwitchContinuity(unittest.TestCase):
    def test_reacquisition_does_not_count_as_uninterrupted(self):
        from tools.residual.reader_substeps_continuity import continuity

        old = [1, 1, 1, 0]
        middle = [1, 0, 1, 0]
        end = [1, 1, 0, 1]
        rows = [old, old, middle, old, end, end]
        self.assertEqual(continuity(rows), dict(before=3, after=3, shared=2, sustained=1))
        for bad in (rows[1:], [*rows[:-1], [1]], [*rows[:-1], [1, 1, 0, -1]]):
            with self.assertRaises(ValueError):
                continuity(bad)

    def test_private_steps_are_checked_before_joining(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from tools.residual.reader_substeps_continuity import switch

        with TemporaryDirectory() as root, patch("tools.residual.reader_substeps_continuity.SIZES", {"fresh": 2}):
            value, fields = (Path(root)/task for task in ("v", "f"))
            for folder, steps in ((value, (9216, 12288)), (fields, (15360, 18432, 21504, 24576))):
                folder.mkdir()
                records = []
                for step in steps:
                    record = dict(step=step, scores={"fresh": {"fields": {"26": {"groups": [1, int(step != 18432)]}}}})
                    records.append(record)
                    (folder/f"step-{step}.json").write_text(json.dumps(record))
                data = dict(rows=records, sha256=folder.name, design=dict(parent="v"))
                (folder/"run.json").write_text(json.dumps(data))
            result = switch(value, fields)
            self.assertEqual(result["counts"]["fresh"], dict(before=2, after=2, shared=2, sustained=1))
            self.assertNotIn('"groups"', json.dumps(result))
            (fields/"step-18432.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Changed reading"):
                switch(value, fields)
            data["design"]["parent"] = "other"
            (fields/"run.json").write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Broken link"):
                switch(value, fields)


class FieldEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.residual.reader_substeps_selection import load

        cls.runs = load()

    def test_archives_and_exact_report(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_fields import ROOT

        pins = {
            7612: "fbe9db0951d233d42f239a6eaa5f2aa1c88341209fce54bc694e3e0b0b1b90c8",
            7613: "c1498765b85f88d9ea5d42ebaccfdc629b0f1a30cb2afe708dc67adb5deb4054",
            7614: "476898a8e2df02709415991932ad7251a48ccc38d8ea4a9765e41867426ff2d9",
        }
        for seed, pin in pins.items():
            path = ROOT/f"fields-{seed}-sequence-staged.json"
            self.assertEqual(file_sha256(path), pin)
            raw = path.read_bytes()
            for term in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/', b'hostname'):
                self.assertNotIn(term, raw)
        from tools.residual.reader_substeps_selection import switch_report
        self.assertEqual(file_sha256(ROOT/"value-continuity.json"),
                         "582ea0c915471a04b75793f0351a03381cf890a59b3a5156b49aa9a2e5555dce")
        written = (ROOT/"SELECTION.md").read_text()
        self.assertIn(switch_report(self.runs), written)
        for section in report(self.runs).values():
            self.assertEqual(written.count(section), 1)

    def test_two_field_prompts_and_prior_coverage(self):
        expected = {
            7612: ((546, 121, 0), (99, 1, 0)),
            7613: ((1069, 1055, 0), (0, 0, 0)),
            7614: ((1041, 945, 0), (76, 0, 0)),
        }
        for seed, arms in expected.items():
            for arch, counts in zip(("packet", "sequence"), arms, strict=True):
                v, f = self.runs[arch][seed]
                old, new = (block["rows"][-1]["scores"]["fresh"] for block in (v, f))
                conflict = new["selection"]["conflict"]
                self.assertEqual((conflict["both"], conflict["membership"]["strict"],
                                  conflict["change"]["retained"]), counts)
                self.assertLessEqual(conflict["change"]["retained"],
                                     old["selection"]["conflict"]["membership"]["strict"])
                self.assertEqual(sum(partition(new, 1152, True)), 1152)

    def test_reject_shifted_seed_or_changed_parent(self):
        from copy import deepcopy

        changed = deepcopy(self.runs)
        changed["sequence"][7612][1]["design"]["parent"] = changed["sequence"][7613][0]["sha256"]
        with self.assertRaisesRegex(ValueError, "parent"):
            report(changed)
        changed["sequence"][7612] = changed["sequence"][7613]
        with self.assertRaisesRegex(ValueError, "starts"):
            report(changed)

    def test_unlinked_and_impossible_continuity(self):
        import json
        from tools.residual.reader_substeps_fields import ROOT
        from tools.residual.reader_substeps_selection import continuity_table

        records = json.loads((ROOT/"value-continuity.json").read_bytes())
        record = records["7612-sequence"]
        record["counts"]["fresh"]["sustained"] = record["counts"]["fresh"]["shared"]+1
        with self.assertRaisesRegex(ValueError, "Impossible switch"):
            continuity_table(self.runs, records)
        record["reports"] = records["7612-packet"]["reports"]
        with self.assertRaisesRegex(ValueError, "receipt"):
            continuity_table(self.runs, records)

    def test_7613_location_and_field_use_diverge(self):
        scores = self.runs["sequence"][7613][1]["rows"][-1]["scores"]
        for split in ("practice", "validation", "fresh"):
            self.assertEqual(scores[split]["selection"]["conflict"]["both"], 0)
        fresh = scores["fresh"]
        self.assertEqual(fresh["selection"]["conflict"]["changed"], 18)
        for prompt, correct in (("29", 107), ("30", 95)):
            cell = fresh["fields"][prompt]
            self.assertEqual(cell["block4"]["right"], 1150)
            self.assertEqual(cell["stages"][-1]["stop"], 1152)
            self.assertEqual(cell["block4"]["right_exact"], correct)
            self.assertEqual(cell["stages"][-1]["common"]["distinct"], 7)
