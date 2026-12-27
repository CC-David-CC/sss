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
            "compare-7612-sequence-interleaved-49152.json": "406a26edbb61be69c3b242a9f59cdb6864a4d34aec17cbd85714f4e3b8e71cbb",
            "compare-7613-sequence-interleaved-49152.json": "1335356b75e71923e12d3250c2ca67c5690906fa86c1efa03f0a0c4962393648",
            "compare-7614-sequence-interleaved-49152.json": "05f207f5e1cb62d5bf100eece65538cb7f049f10844e05945e14ccacacd654ac",
            "schedule-pairs-sequence-interleaved.json": "c894e37ca86af700a96a8e0b2e9997955964a0081b145993ed094049cf818ec3",
        }
        for name, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"INTERLEAVED-SEQUENCE-49152.md").read_text()
        arch, control = "sequence", "interleaved"
        staged = cohort(arch, "staged")
        other = cohort(arch, control)
        from tools.residual.reader_substeps_calls import report as calls
        self.assertIn(calls(arch, control, staged, other), body)
        paired = json.loads((ROOT/"schedule-pairs-sequence-interleaved.json").read_bytes())
        primary = report(arch, control, staged, other, paired)
        trajectory = paths.report(other)
        # The paired edit table already includes the control rows plus response diversity.
        for row in trajectory.pop("edits").splitlines()[2:]:
            seed, rest = row[1:].split("|", 1)
            self.assertIn(f"|{seed}|{control}|{rest}", primary["causal"])
        audit = [primary, trajectory, edits(arch, control, staged, other)]
        for sections in audit:
            for name, table in sections.items():
                with self.subTest(name=name):
                    self.assertIn(table, body)
