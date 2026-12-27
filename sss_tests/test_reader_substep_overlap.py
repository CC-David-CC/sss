import unittest

from tools.residual.reader_substeps_overlap import compare, retained


class PairedMasks(unittest.TestCase):
    def test_new_and_retained_are_distinct(self):
        self.assertEqual(retained([1, 0, 0], [1, 1, 1], [1, 1, 0]), ([1, 1, 0], 1))
        for bad in ([], [-1], [1, 0], [0.5], [True]):
            with self.assertRaisesRegex(ValueError, "memberships"):
                retained([0], [1], bad)

    def test_equal_counts_can_hide_opposite_tables(self):
        a = [1]*24+[0]*24
        b = a[::-1]
        baseline = [0]*48
        score = compare((baseline, a, a), (b, b, b))
        self.assertEqual(score["packet_ahead"], 1)
        self.assertEqual(score["sequence_ahead"], 1)
        self.assertEqual(score["both"], 0)
        self.assertEqual(score["packet_new"], 24)
        self.assertEqual(score["sequence_new"], 0)
        self.assertAlmostEqual(score["table_sd"], 24*2**.5)
        self.assertEqual(compare((a, a, a), (a, a, a))["both"], 24)
        with self.assertRaisesRegex(ValueError, "tables"):
            compare((a, a, a), (a[:-1],)*3)

    def test_mismatched_reader_cannot_claim_the_same_groups(self):
        from tools.residual.reader_substeps_paired import pairs
        with self.assertRaisesRegex(ValueError, "Missing pair"):
            list(pairs({"packet": {}}))

    def test_only_validated_memberships_enter_overlap(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from tools.residual.reader_substeps import reduce

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            receipt = folder/"receipt"
            receipt.write_text("pin 42 3")
            rows = []
            for step in (0, 96, 9216, 12288):
                item = dict(step=step, scores={"fresh": {"fields": {"26": {"groups": [0, int(step > 0)]}}}})
                (folder/f"step-{step}.json").write_text(json.dumps(item))
                rows.append(item)
            (folder/"run.json").write_text(json.dumps(dict(rows=rows)))
            masks = {}
            with patch("tools.residual.reader_substeps.verify", side_effect=lambda data: data):
                result = reduce(folder, receipt, value_groups=masks)
                self.assertNotIn('"groups"', json.dumps(result))
                self.assertEqual(list(masks), [0, 9216, 12288])
                self.assertEqual(masks[9216]["fresh"], (0, 1))
                with self.assertRaisesRegex(ValueError, "Repeated membership"):
                    reduce(folder, receipt, value_groups=masks)
                rows[2]["scores"]["fresh"]["fields"]["26"]["groups"] = [1, 0]
                (folder/"step-9216.json").write_text(json.dumps(rows[2]))
                with self.assertRaisesRegex(ValueError, "Changed step"):
                    reduce(folder, receipt, value_groups={})


class PairedValueEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        from tools.residual.reader_substeps_paired import ROOT, load

        cls.runs = load()
        cls.root = ROOT
        cls.overlap = json.loads((ROOT/"value-overlap.json").read_bytes())

    def test_frozen_aggregates_and_intersections(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_paired import report

        pins = {
            7612: "1010b95c5631d227443a4ecccd5a253f9ae0b37172e6e39f61a7ce000946d8eb",
            7613: "295a61682f91f18ab0f52b09a75c9e3aa78fa5c528bcb774ea4a0f03fb163b65",
            7614: "13809fa3abdd4f7b901b251d90fe49b896759051382cbc6a565963b3823b60a7",
        }
        for seed, pin in pins.items():
            path = self.root/f"public-{seed}-sequence-staged.json"
            self.assertEqual(file_sha256(path), pin)
            raw = path.read_bytes()
            for term in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/', b'hostname'):
                self.assertNotIn(term, raw)
        self.assertEqual(file_sha256(self.root/"value-overlap.json"),
                         "d68fdda4b1223ec1229b046e3e843e287c8780bca6556ffba6d16c34e601a90a")
        written = (self.root/"PAIR.md").read_text()
        for section in report(self.runs, self.overlap).values():
            self.assertEqual(written.count(section), 1)

    def test_reject_changed_binding_and_impossible_table_results(self):
        from copy import deepcopy
        from tools.residual.reader_substeps_paired import intersections

        changed = deepcopy(self.overlap)
        changed[0]["reports"]["sequence"] = changed[1]["reports"]["sequence"]
        with self.assertRaisesRegex(ValueError, "Mismatched overlap"):
            intersections(self.runs, changed)
        for field, value in (("both", 2000), ("packet_new", 2000), ("sequence_ahead", 49),
                             ("table_sd", 0.12345)):
            changed = deepcopy(self.overlap)
            changed[0]["counts"]["fresh"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                intersections(self.runs, changed)

    def test_rebuild_all_six_panels(self):
        from xml.etree import ElementTree
        from tools.residual.reader_substeps_chart import chart

        svg = chart(self.runs)
        self.assertEqual(svg, (self.root/"single-read.svg").read_text())
        labels = [node.text for node in ElementTree.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")]
        for arch, arms in self.runs.items():
            for seed in arms:
                self.assertEqual(labels.count(f"{arch.title()}   /   {seed}"), 1)
        self.assertEqual(labels.count("12,288"), 6)

    def test_fresh_endpoint_and_paired_retention(self):
        from tools.residual.reader_substeps_summary import milestones, read

        expected = {
            7612: ((1144, 1108, 1108), (1136, 1074, 501)),
            7613: ((1152, 1152, 1152), (92, 0, 0)),
            7614: ((1152, 1152, 1152), (963, 523, 384)),
        }
        for seed, arms in expected.items():
            for arch, counts in zip(("packet", "sequence"), arms, strict=True):
                rows = self.runs[arch][seed][0]["rows"]
                fresh = read(rows[-1], "fresh")
                self.assertEqual((fresh["stages"][-1]["exact"], fresh["membership"]["strict"],
                                  fresh["change"]["retained"]), counts)
                self.assertFalse(milestones(rows)["delayed"])
