"""Rebuild the sequence schedules from verified development receipts."""

import json
import unittest

from sss.records import file_sha256
from tools.residual import reader_substeps_trajectories as paths
from tools.residual.reader_substeps_curricula import compare
from tools.residual.reader_substeps_schedule_edits import report as edits
from tools.residual.reader_substeps_schedule_pairs import ROOT, cohort, report


class FinalSchedules(unittest.TestCase):
    def test_schedule_readings(self):
        pins = {
            "compare-7612-sequence-direct-49152.json": "cb32be08e3c57ae520959730ef28b74aa7199c21ea2a78f6071b06560228fe87",
            "compare-7613-sequence-direct-49152.json": "4788ef2619c7a541cc5ea32dc944321aacdc9ac39c527547a789cd258dee3c78",
            "compare-7614-sequence-direct-49152.json": "147e8600b6f5861db3bc45092d9eb359a748d88c49d6d079f2696aca316449ba",
            "schedule-pairs-sequence-direct.json": "da34940431c06881531188ac49ff5bb6052d2760e60c7c42bf075190dee0e061",
        }
        for name, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"DIRECT-SEQUENCE-49152.md").read_text()
        arch, control = "sequence", "direct"
        staged = cohort(arch, "staged")
        other = cohort(arch, control)
        paired = json.loads((ROOT/"schedule-pairs-sequence-direct.json").read_bytes())
        primary = report(arch, control, staged, other, paired)
        trajectory = paths.report(other)
        # The paired edit table already includes the control rows plus response diversity.
        for row in trajectory.pop("edits").splitlines()[2:]:
            seed, rest = row[1:].split("|", 1)
            self.assertIn(f"|{seed}|{control}|{rest}", primary["causal"])
        audit = [primary, trajectory, edits(arch, control, staged, other)]
        shorter = {s: arm[:2] for s, arm in other.items()}
        audit.append(compare(staged, shorter, arch, control, 49152, "composition"))
        for sections in audit:
            for name, table in sections.items():
                with self.subTest(name=name):
                    self.assertIn(table, body)
