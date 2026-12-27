import unittest

from tools.residual.reader_substeps_order_chart import count, draw


class ReorderChart(unittest.TestCase):
    def test_invariance_does_not_imply_correctness(self):
        stage = dict(exact=144, strict=0, common=dict(families=1728),
                     edits=dict(key=dict(both=0, flips=0), order=dict(both=144, flips=0)))
        cell = dict(membership=dict(n=1728), stages=[stage])
        self.assertEqual(count(cell, 1728), (144, 0))
        with self.assertRaises(ValueError):
            count(cell, 2304)
        stage["edits"]["order"]["both"] = 143
        with self.assertRaises(ValueError):
            count(cell, 1728)

    def test_missing_pairs_never_plot(self):
        with self.assertRaisesRegex(ValueError, "Missing reader"):
            draw({"packet": {}}, "direct")

    def test_direct_paired_chart(self):
        from xml.etree import ElementTree

        from tools.residual.reader_substeps_control_pairs import ARCHES
        from tools.residual.reader_substeps_trajectories import ROOT, cohort

        runs = {arch: cohort(arch, "direct", 36864) for arch in ARCHES}
        source = (ROOT/"order-direct-36864.svg").read_text()
        self.assertEqual(source, draw(runs, "direct"))
        root = ElementTree.fromstring(source)
        self.assertEqual(len(root.findall(".//{http://www.w3.org/2000/svg}rect/{http://www.w3.org/2000/svg}title")), 72)

    def test_interleaved_paired_chart(self):
        from xml.etree import ElementTree

        from tools.residual.reader_substeps_control_pairs import ARCHES
        from tools.residual.reader_substeps_trajectories import ROOT, cohort

        runs = {arch: cohort(arch, "interleaved", 36864) for arch in ARCHES}
        source = (ROOT/"order-interleaved-36864.svg").read_text()
        self.assertEqual(source, draw(runs, "interleaved"))
        root = ElementTree.fromstring(source)
        self.assertEqual(len(root.findall(".//{http://www.w3.org/2000/svg}rect/{http://www.w3.org/2000/svg}title")), 72)
