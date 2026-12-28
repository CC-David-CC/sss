"""Frozen identities and the same-table controls for key decoding."""

from pathlib import Path
import unittest

from sss.suites.ascii_school.reader_key_rank import beats_controls, census, readings, schedule
from sss.suites.ascii_school.reader_substeps import panels


class KeyRanks(unittest.TestCase):
    def test_six_snapshots(self):
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        grid = readings(root)
        self.assertEqual(tuple(grid), schedule())
        self.assertEqual(len({v["rows"][-1]["model"] for v in grid.values()}), 6)
        for seed in (7612, 7613, 7614):
            self.assertEqual(grid[52224, seed]["design"]["parent"], grid[49152, seed]["sha256"])

    def test_binding_and_balanced_edits(self):
        data = panels()
        for panel in ("validation", "fresh"):
            single, paths = census(data[panel])
            self.assertEqual((len(single), len(paths)), (2304, 4608))
            for req, correct, wrong in single:
                self.assertEqual(req.table[correct][:2], (req.key, 12+req.ops[0]))
                self.assertEqual(req.table[wrong][:2], ((req.key+1) % 12, 12+req.ops[0]))
            for req, left, base, true, swap in paths:
                self.assertEqual(req.inputs()[0], single[left][0].inputs()[0])
                self.assertEqual(req.inputs()[1], single[base][0].inputs()[0][1])
                self.assertEqual(single[true][0].key ^ 1, single[swap][0].key)
                self.assertEqual(single[true][0].answer(), req.answer())
                self.assertNotEqual(single[swap][0].answer(), req.answer())

    def test_no_duplicate_or_identity_edit(self):
        pair = panels()["practice"][0]
        for items in ([], [pair, pair], [(pair[0], pair[0])]):
            with self.assertRaises(ValueError):
                census(items)

    def test_ties_and_disjoint_labels(self):
        self.assertFalse(beats_controls(576, 48, 0))
        self.assertFalse(beats_controls(576, 49, 49))
        self.assertTrue(beats_controls(576, 49, 48))
        for args in ((576, 288, 289), (575, 0, 0), (12, True, 0), (12, -1, 0)):
            with self.assertRaises(ValueError):
                beats_controls(*args)
