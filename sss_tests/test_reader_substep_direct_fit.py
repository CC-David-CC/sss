import unittest
from copy import deepcopy

from tools.residual.reader_substeps_direct_fit import block_means, edit_response, windows_of


def interval(step, n, value):
    return dict(step=step, interval={"C": dict(count=n, mean=[value]*14)})


class BlockMeans(unittest.TestCase):
    def test_plot_must_match_interval_boundaries(self):
        rows = [interval(768, 768, 4.), interval(3072, 2304, 8.)]
        rows.extend(interval(step, 3072, 3.) for step in (6144, 9216, 12288))
        block = dict(design=dict(start=0), rows=rows)
        self.assertEqual([a[0] for a in windows_of(block, 3072)], [7., 3., 3., 3.])
        self.assertEqual(block_means(block)[0], 4.)
        rows[1:3] = [interval(6144, 5376, 4.)]
        with self.assertRaises(ValueError):
            windows_of(block, 3072)

    def test_direction_is_distinct_from_distance(self):
        key = dict(state=5., logits=6., before=2., after=-1.)
        stage = dict(edits=dict(key=key, order=dict(state=3., logits=4.)))
        self.assertEqual(edit_response(stage), (5., 6., 3., 4., 3.))
        key.update(before=-1., after=2.)
        self.assertEqual(edit_response(stage), (5., 6., 3., 4., -3.))
        key.update(state=-1.)
        with self.assertRaises(ValueError):
            edit_response(stage)

    def test_weighted_cost_including_initialization(self):
        block = dict(design=dict(start=0), rows=[
            dict(step=0, interval={}), interval(3072, 3072, 2.0), interval(12288, 9216, 6.0)])
        self.assertEqual(block_means(block), (5.,)*14)
        block = dict(design=dict(start=12288), rows=[interval(24576, 12288, 1.)])
        self.assertEqual(block_means(block), (1.,)*14)

    def test_wrong_task_or_count_cannot_compare(self):
        block = dict(design=dict(start=0), rows=[
            dict(step=0, interval={}), interval(3072, 3072, 2.), interval(12288, 9216, 6.)])
        for case in ("skip", "wrong n", "F", "short", "NaN", "initial"):
            bad = deepcopy(block)
            rows = bad["rows"]
            if case == "skip":
                rows.pop()
            elif case == "wrong n":
                rows[1]["interval"]["C"]["count"] = 6144
            elif case == "F":
                rows[2]["interval"]["F"] = rows[2]["interval"].pop("C")
            elif case == "short":
                rows[2]["interval"]["C"]["mean"].pop()
            elif case == "NaN":
                rows[2]["interval"]["C"]["mean"][1] = float("nan")
            else:
                rows[0]["interval"] = {"C": {}}
            with self.subTest(case=case), self.assertRaises(ValueError):
                block_means(bad)

    def test_measured_packet_pair(self):
        from xml.etree import ElementTree

        from sss.records import file_sha256
        from tools.residual.reader_substeps_direct_fit import SEEDS, chart, report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "a32c7e7ba7f465d64582c66eba514f999d022ea896cb7417e031b423e54a3202",
            "f19c5f0f93f246781303c9b482e7d977f2bd28277a7a56cdcdadbee7ebd0db99",
            "dbb7aa0f8d2b2d9be54e7eb3825a48b798cf54aa600bbfd1a5d71888865ea9d3",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-packet-direct-24576.json"), pin)
        body = (ROOT/"FIT-PACKET.md").read_text()
        for section in report("packet").values():
            self.assertIn(section, body)
        picture = chart("packet")
        self.assertEqual((ROOT/"fit-packet.svg").read_bytes(), picture.encode())
        root = ElementTree.fromstring(picture)
        self.assertEqual(len(root.findall(".//{*}circle")), 96)
        self.assertEqual(len(root.findall(".//{*}polyline")), 12)

    def test_measured_sequence_pair(self):
        from xml.etree import ElementTree

        from sss.records import file_sha256
        from tools.residual.reader_substeps_direct_fit import SEEDS, chart, report
        from tools.residual.reader_substeps_trajectories import ROOT

        pins = (
            "2035c5715f0955d8b2234539404c45d6a84bd055c3c93312c79dc0b3e619bce8",
            "b7176e42c1274c14167ebc1a6ccc07df3109b5026b53a53de7a4aacf575000a0",
            "08d10efec70e25198ae0dfccf7dff0968cd921d9aaa099273ad0b12774ec7e69",
        )
        for seed, pin in zip(SEEDS, pins, strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-sequence-direct-24576.json"), pin)
        body = (ROOT/"FIT-SEQUENCE.md").read_text()
        for section in report("sequence").values():
            self.assertIn(section, body)
        picture = chart("sequence")
        self.assertEqual((ROOT/"fit-sequence.svg").read_bytes(), picture.encode())
        root = ElementTree.fromstring(picture)
        self.assertEqual(len(root.findall(".//{*}circle")), 96)
        self.assertEqual(len(root.findall(".//{*}polyline")), 12)
