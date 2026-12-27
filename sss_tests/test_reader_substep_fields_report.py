import unittest

from tools.residual.reader_substeps import aggregates
from tools.residual.reader_substeps_fields import changes


class FieldTransitions(unittest.TestCase):
    def test_value_uses_previous_reading_and_selection_uses_previous_boundary(self):
        masks = {}
        start = {"fields": {"26": {"groups": [1, 1]}, "29": {"groups": [1, 0]}},
                 "selection": {"conflict": {"groups": [0, 1]}}}
        middle = {"fields": {"26": {"groups": [0, 0]}}}
        final = {"fields": {"26": {"groups": [1, 1]}, "29": {"groups": [0, 1]}},
                 "selection": {"conflict": {"groups": [1, 1]}}}
        for observation in start, middle, final:
            aggregates(observation, masks)
        for previous, task, key, expected in (
                (middle, "fields", "26", (0, 0, 2)),
                (start, "fields", "29", (0, 1, 1)),
                (start, "selection", "conflict", (1, 0, 1))):
            cell = final[task][key]
            changes(previous[task][key], cell)
            self.assertEqual(cell["change"], dict(zip(("retained", "lost", "gained"), expected)))
        with self.assertRaisesRegex(ValueError, "intersection"):
            changes(start["fields"]["26"], final["fields"]["26"])

    def test_reject_impossible_or_fractional_turnover(self):
        old = dict(membership=dict(n=4, strict=3))
        for kept, lost, gained in [(1, 2, 2), (2.0, 1, 1), (2, True, 1), (4, -1, -1)]:
            with self.subTest(kept=kept), self.assertRaisesRegex(ValueError, "intersection"):
                changes(old, dict(**old, change=dict(retained=kept, lost=lost, gained=gained)))


class FieldReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.residual.reader_substeps_field_summary import load
        cls.runs = load()

    def test_boundary_and_archive_are_bound_to_the_same_reader(self):
        from copy import deepcopy
        from tools.residual.reader_substeps_fields import parent, verify

        before = parent(7612)
        for key in ("seed", "order", "boundary", "parent", "fields"):
            wrong = deepcopy(self.runs[7612])
            wrong["design"][key] = self.runs[7613]["design"][key] if key != "fields" else "wrong"
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "task switch"):
                verify(wrong, before)
        broken = deepcopy(self.runs[7612])
        broken["archive"] = self.runs[7613]["archive"]
        with self.assertRaisesRegex(ValueError, "receipt"):
            verify(broken, before)
        wrong = deepcopy(self.runs[7612])
        wrong["rows"][-1]["scores"]["fresh"]["selection"]["conflict"]["change"]["retained"] += 1
        with self.assertRaisesRegex(ValueError, "intersection"):
            verify(wrong, before)

    def test_all_fields_and_programs_accounted_for(self):
        from tools.residual.reader_substeps_field_summary import summaries
        from tools.residual.reader_substeps_fields import ROOT

        with self.assertRaises(ValueError):
            summaries({7612: self.runs[7612]})
        text = (ROOT/"FIELDS.md").read_text()
        for table in summaries(self.runs).values():
            self.assertIn(table, text)
        for seed, run in self.runs.items():
            self.assertNotIn('"groups"', (ROOT/f"fields-{seed}-packet-staged.json").read_text())
            for panel in run["rows"][-1]["scores"].values():
                for key in ("29", "30"):
                    cell = panel["fields"][key]
                    self.assertEqual(cell["change"]["retained"], 0)
                    self.assertEqual(cell["change"]["gained"], cell["membership"]["strict"])
                for k in ("familiar", "omitted"):
                    self.assertEqual(panel["reuse"]["30"]["free"][k]["change"]["retained"], 0)

    def test_fresh_outcomes_from_pinned_records(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_fields import ROOT

        pins = (
            "1335a3aca41a2367b59ddbcff4e0235410a9a0f764bb6fdce0fdccfcb4b2bb5f",
            "04312f2f39823f67be8ecae70791abcfa82aa7a52323af7bcbd08df2d9360884",
            "5463ce30cdcae75878fa771ddd344c73aa7f8355c672f65b191d56743104ffa3",
        )
        for seed, pin, strict, path, kept in zip((7612, 7613, 7614), pins, (121, 1055, 945),
                                                 (490, 568, 556), (995, 1133, 1113), strict=True):
            self.assertEqual(file_sha256(ROOT/f"fields-{seed}-packet-staged.json"), pin)
            panel = self.runs[seed]["rows"][-1]["scores"]["fresh"]
            self.assertEqual(panel["selection"]["conflict"]["membership"], dict(n=1072, strict=strict))
            self.assertEqual(panel["reuse"]["30"]["free"]["omitted"]["membership"]["strict"], path)
            self.assertEqual(panel["fields"]["26"]["change"]["retained"], kept)
            self.assertTrue(all(v["block4"]["right"] == 1152 for v in panel["fields"].values()))
            for cell in panel["native"]["cells"].values():
                self.assertEqual(cell["membership"]["strict"], 0)
