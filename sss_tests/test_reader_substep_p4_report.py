from copy import deepcopy
import unittest

from sss.records import digest
from tools.residual.reader_substeps_p4 import ROOT, anchors, load, report, verify


class OriginalHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = load()

    def test_address_readers_are_replayed_and_complete(self):
        for seed, base, fresh in zip((7612, 7613, 7614), (190, 1144, 1145), (2, 1079, 1137), strict=True):
            left, right = self.blocks[seed]
            self.assertEqual(left["boundary"]["validation"]["fields"]["26"]["stages"][-1]["exact"], base)
            self.assertEqual(left["boundary"]["fresh"]["fields"]["26"]["membership"]["strict"], fresh)
            self.assertEqual(left["sha256"], right["design"]["parent"])
            self.assertEqual(left["design"]["parent"], anchors()[seed]["sha256"])
        text = (ROOT/"P4.md").read_text()
        for block in report(self.blocks).values():
            self.assertIn(block, text)

    def test_changed_replay_cannot_pass_a_new_checksum(self):
        for i, split, step in ((0, "validation", 2304), (1, "fresh", 6144)):
            parent = anchors()[7612] if i == 0 else self.blocks[7612][0]
            bad = deepcopy(self.blocks[7612][i])
            bad["boundary"][split]["fields"]["26"]["stages"][-1]["margin"] += 1.
            with self.assertRaisesRegex(ValueError, "readback"):
                verify(bad, parent, 7612, step)
            bad["archive"]["aggregate"] = digest({k: v for k, v in bad.items() if k != "archive"})
            with self.assertRaisesRegex(ValueError, "Boundary"):
                verify(bad, parent, 7612, step)

    def test_changed_order_and_mixed_parents_are_rejected(self):
        left, right = self.blocks[7612]
        with self.assertRaisesRegex(ValueError, "trajectory"):
            verify(right, self.blocks[7613][0], 7612, 6144)
        bad = deepcopy(right)
        bad["design"]["order"] = left["design"]["order"]
        bad["archive"]["aggregate"] = digest({k: v for k, v in bad.items() if k != "archive"})
        with self.assertRaisesRegex(ValueError, "trajectory"):
            verify(bad, left, 7612, 6144)

    def test_new_gain_excludes_old_success_and_one_time_wins(self):
        from tools.residual.reader_substeps_p4 import additions
        self.assertEqual(additions([1, 0, 0, 0], [1, 0, 1, 1], [1, 1, 0, 1]), 1)
        self.assertEqual(additions([1, 1], [1, 0], [1, 1]), 0)
        for mask in ([], [1], [2, 0]):
            with self.assertRaises(ValueError):
                additions([0, 0], mask, [0, 1])

    def test_terminal_controls(self):
        from sss.records import file_sha256
        self.assertEqual(file_sha256(ROOT/"p4-6144.jsonl"),
                         "3d65c2e45e17a4d719c8588c0e46a44c72421c019b1104b15abc6efaaaf7dac9")
        self.assertEqual(file_sha256(ROOT/"p4-12288.jsonl"),
                         "27365226867497b50eee943210d4069db7e74a08f5f3d7257dc9a14cae12f4e2")
        for _, run in self.blocks.values():
            for panel in ("fresh", "validation"):
                scores = run["rows"][-1]["scores"][panel]
                cell = scores["fields"]["26"]
                self.assertEqual(cell["membership"]["strict"], 1152)
                self.assertGreaterEqual(cell["change"]["retained"], 1037)
                self.assertTrue(all(cell["controls"][key]["strict"] == 0
                                    for key in ("identity", "blind", "constant", "fixed", "shifted")))
                self.assertEqual(scores["selection"]["conflict"]["both"], 0)
