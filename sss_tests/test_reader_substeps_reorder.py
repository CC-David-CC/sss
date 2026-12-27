"""Check the public counts against both measured histories and known small examples."""

import copy
import unittest
from xml.etree import ElementTree

from tools.residual.reader_substeps_fields import ROOT
from tools.residual.reader_substeps_reorder import Changes, chart, counts, observations, summarize


def family(n, original, kept, gained, order_flips, key_both, key_flips):
    edits = {"order": {"both": kept, "flips": order_flips}, "key": {"both": key_both, "flips": key_flips}}
    common = {"total": 6*n, "families": n, "exact": 5*original+kept+gained}
    return {"membership": {"n": n, "strict": 0},
            "stages": [{"exact": original, "edits": edits, "strict": 0, "common": common}]}


class SmallPanels(unittest.TestCase):
    def setUp(self):
        self.cells = {"familiar": family(6, 4, 3, 1, 2, 3, 5),
                      "omitted": family(2, 0, 0, 0, 1, 0, 2)}

    def test_canceling_turnover(self):
        r = summarize(self.cells, 2)
        self.assertEqual(r, Changes(8, 3, 1, 1, 3, 7, 3, (2, 3)))
        self.assertEqual(r.same_wrong, 2)

    def test_constant_and_solver(self):
        for solve in (False, True):
            n = 48
            cells = {}
            for name, size in (("familiar", 36), ("omitted", 12)):
                hits = size if solve else size//12
                cells[name] = family(size, hits, hits, 0, 0, size*solve, size*solve)
            r = summarize(cells, n//4)
            self.assertEqual(r.same_wrong, 0 if solve else 44)
            self.assertEqual(r.overlap, (n, n) if solve else (0, 0))

    def test_invalid_panel(self):
        for name, value in (("n", 5), ("strict", 1)):
            cells = copy.deepcopy(self.cells)
            cells["familiar"]["membership"][name] = value
            with self.assertRaises(ValueError):
                summarize(cells, 2)
        del self.cells["omitted"]
        with self.assertRaises(ValueError):
            summarize(self.cells, 2)

    def test_impossible_change_counts(self):
        for edit, stat, value in (("key", "flips", 7), ("key", "flips", True),
                                  ("key", "both", 5), ("order", "flips", 0),
                                  ("order", "both", 1), ("order", "flips", 4)):
            with self.subTest(edit=edit, stat=stat, value=value), self.assertRaises(ValueError):
                cells = copy.deepcopy(self.cells)
                cells["familiar"]["stages"][0]["edits"][edit][stat] = value
                summarize(cells, 2)


class PacketHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = observations()

    def test_each_total_matches_original_report(self):
        self.assertEqual(len(self.rows), 18)
        report = (ROOT/"DIRECT-PACKET-36864.md").read_text()
        for (panel, seed, schedule), r in self.rows.items():
            self.assertIn(f"|{seed}|{panel}|{schedule}|{r.n}|{r.kept+r.lost}|{r.kept+r.gained}|"
                          f"{r.kept}|{r.lost}|{r.gained}|", report)
            self.assertLessEqual(r.lost+r.gained, r.order_flips)
            self.assertGreaterEqual(r.same_wrong, 0)

    def test_different_failure_modes(self):
        self.assertEqual(self.rows["fresh", 7612, "direct"].same_wrong, 2111)
        self.assertEqual(self.rows["fresh", 7612, "staged"].overlap, (1722, 1723))
        self.assertEqual(self.rows["fresh", 7613, "direct"], Changes(2304, 80, 156, 151, 1706, 2056, 23, (0, 23)))
        self.assertEqual(self.rows["fresh", 7614, "direct"].key_both, 21)

    def test_public_artifacts(self):
        svg = chart(self.rows)
        self.assertEqual(svg+"\n", (ROOT/"reorder-36864.svg").read_text())
        self.assertIn(counts(self.rows), (ROOT/"REORDER-36864.md").read_text())
        tree = ElementTree.fromstring(svg)
        self.assertEqual(tree.attrib["role"], "img")
        self.assertIsNotNone(tree.find("{*}desc"))
        self.assertTrue(all(float(r.attrib["width"]) > 0 for r in tree.findall(".//{*}rect")))
        self.assertIn("7613 direct, Gained 151", svg)
        self.assertIn("7612 staged, Both right 1,727", svg)
