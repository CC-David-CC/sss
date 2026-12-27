"""Rebuild the 86016 staged packet comparison from all three sealed histories."""

import unittest

from sss.records import file_sha256
from tools.residual.reader_substeps_extension_chart import chart
from tools.residual.reader_substeps_persistence import report as intervals
from tools.residual.reader_substeps_program import report as edits
from tools.residual.reader_substeps_trajectories import ROOT, extended_report


class StagedContinuation(unittest.TestCase):
    def test_verified_readings(self):
        for name, pin in {
            "compare-7612-packet-staged-86016.json": "6a5698de95019a0167d31191fee7241e9f496db4ccb34f17bf5b8c1a1f4710e6",
            "compare-7613-packet-staged-86016.json": "4c43e952695abb45d367900fd0cd4be439725888139b13ee884c2b09bfeccecf",
            "compare-7614-packet-staged-86016.json": "edf7a2de32b2eb8f537cc4b4ead4ad4f6b58ef946a735a2587f5c2fa25e548d5",
            "ext-86016.svg": "15215d0b187addb13e6791c21500b17da9aa205f40b385bedd14d201a5aedd13",
        }.items():
            self.assertEqual(file_sha256(ROOT/name), pin)
        self.assertEqual(chart(86016), (ROOT/"ext-86016.svg").read_text())
        body = (ROOT/"EXT-86016.md").read_text()
        for render in (extended_report, intervals, edits):
            for key, table in render(86016).items():
                with self.subTest(report=render.__module__, section=key):
                    self.assertIn(table, body)
