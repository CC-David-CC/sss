"""Verify that row diagnostics replay exactly the published model comparisons."""

import unittest

from tools.residual.audit_structured_calibration import audit as calibration
from tools.residual.audit_structured_locator import audit as replay


class MatchedDiagnostics(unittest.TestCase):
    def test_same_states_answers_and_read_interventions(self):
        source = {(r["cell"], r["diversity"]): r for r in calibration() if r["records"] == 24}
        diagnostics = replay()
        self.assertEqual(len(diagnostics), len(source))
        for run in diagnostics:
            parent = source.pop((run["cell"], run["diversity"]))
            for key in ("seed", "practice", "validation", "order"):
                self.assertEqual(run[key], parent[key])
            for row, prior in zip(run["rows"], parent["rows"], strict=True):
                self.assertEqual((row["step"], row["model"]), (prior["step"], prior["model"]))
                for stage, old in zip(row["stages"], prior["stages"], strict=True):
                    self.assertEqual(stage["locations"]["attention"]["rows"], old["top_row"])
                    for field in ("exact", "groups", "unique", "stop"):
                        self.assertEqual(stage["free"][field], old[field])
                    for edit, values in old["edits"].items():
                        for key in ("flips", "correct", "both"):
                            self.assertEqual(stage["free"]["edits"][edit][key], values[key])
            for mode, original in (("oracle", "support"), ("wrong", "wrong")):
                new = run["rows"][-1]["patches"][mode]
                old = parent["rows"][-1]["patches"][original]
                self.assertEqual(old, {"exact": new["scores"]["exact"],
                                       "rescued": new["rescued"], "lost": new["lost"]})
        self.assertFalse(source)
