"""Compare only paired interleaved readers on the full fresh panel."""

import unittest
from xml.etree import ElementTree

from tools.residual.reader_substeps_interleaved_chart import ARCHES, SEEDS, draw, series
from tools.residual.reader_substeps_trajectories import cohort


class InterleavedCurve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {a: cohort(a, "interleaved", 12288) for a in ARCHES}

    def test_complete_early_history(self):
        output = ElementTree.fromstring(draw(self.runs, 12288))
        namespace = "{http://www.w3.org/2000/svg}"
        curves = output.findall(".//"+namespace+"polyline")
        self.assertEqual(len(curves), 18)
        self.assertTrue(all(len(path.attrib["points"].split()) == 12 for path in curves))
        self.assertEqual(len(output.findall(".//"+namespace+"circle")), 18*12)
        self.assertEqual([series(self.runs["packet"][s], 12288)[-1][3] for s in SEEDS], [13, 0, 0])

    def test_missing_reading_or_partner(self):
        block = self.runs["packet"][7613][0]
        with self.assertRaisesRegex(ValueError, "Incomplete curve"):
            series([{**block, "rows": block["rows"][1:]}], 12288)
        with self.assertRaisesRegex(ValueError, "Missing reader"):
            draw({"packet": self.runs["packet"]}, 12288)

    def test_paired_second_boundary(self):
        from tools.residual.reader_substeps_control_pairs import compare
        from tools.residual.reader_substeps_trajectories import ROOT

        runs = {a: cohort(a, "interleaved", 24576) for a in ARCHES}
        self.assertEqual((ROOT/"interleaved-24576.svg").read_text(), draw(runs, 24576))
        doc = (ROOT/"INTERLEAVED-24576.md").read_text()
        for section in compare(runs, "interleaved", 24576).values():
            self.assertIn(section, doc)
