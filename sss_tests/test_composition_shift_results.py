from copy import deepcopy
import json
from unittest import TestCase
from xml.etree import ElementTree

from tools.residual.learned import shift_chart as view


class ShiftResults(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = json.loads((view.REPORT/"reference.json").read_bytes())
        cls.data = json.loads((view.REPORT/"join.json").read_bytes())

    def test_reference(self):
        self.assertEqual(self.ref, view.reference())
        for panel in self.ref.values():
            for op in ("AB", "BA"):
                rule = panel[op]
                hist = rule["hits_per_table"]
                self.assertEqual(sum(rule["hits"]), rule["tables"]*12)
                self.assertEqual(sum(hist), rule["tables"])
                self.assertEqual(sum(i*n for i, n in enumerate(hist)), rule["hits"][0])
                self.assertEqual(rule["tables_with_hits"], rule["tables"]-hist[0])
                self.assertLessEqual(rule["both_starting_keys"], rule["hits"][0])

    def test_original_turnover(self):
        grid = view.verify(self.ref, self.data)
        self.assertEqual(len(grid), 12)
        for (panel, step, seed), row in grid.items():
            with self.subTest(panel=panel, step=step, seed=seed):
                counts = (51, 51, 474) if panel == "validation" else (68, 44, 464)
                lost, gained, neither = counts
                self.assertEqual(row["exact_turnover"], dict(both=0, left_only=lost,
                                                            right_only=gained, neither=neither))
                self.assertEqual(row["observed_turnover"], row["exact_turnover"])
                self.assertEqual(row["changed_ending"], 576)

    def test_reject_mismatched_comparisons(self):
        for field, replacement in (("panel", "practice"), ("step", 3072), ("changed_ending", 0)):
            modified = deepcopy(self.data)
            modified["rows"][0][field] = replacement
            with self.assertRaises(ValueError):
                view.verify(self.ref, modified)
        for key, bad in (("same_ending", 577), ("tables_with_hit_mismatch", 49)):
            modified = deepcopy(self.data)
            modified["rows"][0]["plain"][key] = bad
            with self.assertRaises(ValueError):
                view.verify(self.ref, modified)
        modified = deepcopy(self.data)
        modified["rows"][0]["shifted"]["exact_vs_observed"]["left_only"] += 1
        with self.assertRaises(ValueError):
            view.verify(self.ref, modified)

    def test_public_figure(self):
        raw = view.rebuild()
        chart = ElementTree.fromstring(raw)
        self.assertEqual(chart.attrib["viewBox"], "0 0 1100 852")
        self.assertEqual(raw, (view.REPORT/"shift.svg").read_bytes())

    def test_same_keys_and_stopped_answers(self):
        for row in self.data["rows"]:
            for label in ("plain", "shifted"):
                with self.subTest(seed=row["seed"], panel=row["panel"], step=row["step"], label=label):
                    cell = row[label]
                    self.assertEqual(cell["same_ending"], 574 if row["seed"] == 7612 else 576)
                    swap = row["panel"] == "validation" and row["seed"] == 7612 and label == "plain"
                    self.assertEqual(cell["tables_with_hit_mismatch"], 2*int(swap))
                    both = cell["exact_vs_observed"]
                    self.assertEqual((both["left_only"], both["right_only"]), (int(swap), int(swap)))
