"""Rebuild the 98304 staged packet comparison from all three sealed histories."""

import unittest

from sss.records import file_sha256
from tools.residual.reader_substeps_extension_chart import chart
from tools.residual.reader_substeps_persistence import report as intervals
from tools.residual.reader_substeps_program import report as edits
from tools.residual.reader_substeps_trajectories import ROOT, extended_report


class StagedContinuation(unittest.TestCase):
    def test_verified_readings(self):
        for name, pin in {
            "compare-7612-packet-staged-98304.json": "ab23708d52a564da9d766b5f11313e21f7d84de1cf2a6f0aeda5b86838cd4569",
            "compare-7613-packet-staged-98304.json": "12e157fd5e416fdc8e38452474e1da38989f06c44c65d252c2f73a3453fe6b62",
            "compare-7614-packet-staged-98304.json": "36d7ee89d45b7b4a77ba4d6d7f20a3cf9ba1ca5c8b6cfb9513172f98848887db",
            "ext-98304.svg": "696d32b5b2b5d8db8dace870f5be3fd5d64faff9847402f2e87c70b35afaee57",
            "recovery-98304.json": "3402f1daee891b3075d4fa0c8b93a4cea774f7d464d47f4f69d3f2a831c0739e",
            "persistence-wall.json": "61f6002744f4c292b59ffabae42d00806965594f8d5100d01f08b37e7a5493f5",
        }.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        self.assertEqual(chart(98304), (ROOT/"ext-98304.svg").read_text())
        body = (ROOT/"EXT-98304.md").read_text()
        for render in (extended_report, intervals, edits):
            for key, table in render(98304).items():
                with self.subTest(report=render.__module__, section=key):
                    self.assertIn(table, body)

    def test_three_readings_and_cost(self):
        import json

        from tools.residual.reader_substeps_extension_cost import report
        from tools.residual.reader_substeps_recovery import audit

        body = (ROOT/"EXT-98304.md").read_text()
        records = json.loads((ROOT/"recovery-98304.json").read_bytes())
        clocks = json.loads((ROOT/"persistence-wall.json").read_bytes())
        self.assertIn(audit(records, 98304), body)
        self.assertIn(report(clocks, records, 98304), body)
