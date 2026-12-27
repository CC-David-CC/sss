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
            "compare-7612-packet-direct-49152.json": "0c6cd80b81bde25ccba4b733b11d6a38e5e29f0ce2f1c7a0f392083ef04e53d7",
            "compare-7613-packet-direct-49152.json": "da91bb03adc4375f85aed2475fd0789e55983c13affe2ed99aae5c5bcf50c592",
            "compare-7614-packet-direct-49152.json": "dbb56551bab44794e67bc2a5048fced7c2199225c6e7d19b5b679dbfc3d25aeb",
            "schedule-pairs-packet-direct.json": "7631c8edd98511567384d0676e83c25a396baed7f18a8a56dd476a4ce729d379",
        }
        for name, pin in pins.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        body = (ROOT/"DIRECT-PACKET-49152.md").read_text()
        arch, control = "packet", "direct"
        staged = cohort(arch, "staged")
        other = cohort(arch, control)
        paired = json.loads((ROOT/"schedule-pairs-packet-direct.json").read_bytes())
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
