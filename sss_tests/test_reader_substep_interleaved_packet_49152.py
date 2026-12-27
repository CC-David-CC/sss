"""Rebuild the packet schedules from verified development receipts."""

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
            "compare-7612-packet-interleaved-49152.json": "7ea055a304ad3eaf56979974199a58230ee990d1e2b451bd197b19314b7f1a69",
            "compare-7613-packet-interleaved-49152.json": "239cd881c2fc7eafc24cadb1f972f60dd88ef7d4670f55d995a9f54b8e170b3b",
            "compare-7614-packet-interleaved-49152.json": "b7b1156562b2d0e61ac589e50ed21e36a3238b6ea805e764dd7161180f81065c",
            "schedule-pairs-packet-interleaved.json": "d3531d6b34f125e39bc2ce2f87dadb35faecd33318e699e200fc3da218d2e6a3",
        }
        for name, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"INTERLEAVED-PACKET-49152.md").read_text()
        arch, control = "packet", "interleaved"
        staged = cohort(arch, "staged")
        other = cohort(arch, control)
        from tools.residual.reader_substeps_calls import report as calls
        self.assertIn(calls(arch, control, staged, other), body)
        paired = json.loads((ROOT/"schedule-pairs-packet-interleaved.json").read_bytes())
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
