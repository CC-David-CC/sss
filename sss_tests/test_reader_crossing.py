import unittest
from collections import Counter

from sss.suites.ascii_school.reader_crossing import codebook, family
from sss.suites.ascii_school.structured_teaching import panels
from tools.residual.reader_crossing import check_arm


class Crossing(unittest.TestCase):
    def test_scan_counterbalance_and_derangement(self):
        groups = panels()["validation"]
        self.assertEqual(len(groups), 48)
        for i, g in enumerate(groups):
            cases = list(family(g, i))
            self.assertEqual(len(cases), 16)
            self.assertEqual(sorted(codebook(i)), list(range(14, 26)))
            for j, item in enumerate(cases):
                target = cases[j ^ 2]
                self.assertEqual(item.query, target.query)
                self.assertEqual(item.support(), target.support())
                self.assertEqual(target.rows, cases[j ^ 3].rows)
                self.assertEqual(item.value, cases[j ^ 4].value)
                self.assertNotIn(target.value, (item.value, cases[j ^ 3].value))
                self.assertEqual(Counter(v for *_, v in item.rows), {v: 2 for v in range(14, 26)})

    def test_reject_copy_and_invalid_edits(self):
        row = dict(answers=768, groups=48, given_correct=768, sources_correct=768, own=0, diagonal=0,
                   stops=768, seconds=1, margin=1, edits={
                       k: dict(both=n, flips=0 if k == "order" else n)
                       for k, n in zip(("key", "relation", "payload", "order"), (192, 192, 384, 384))})
        check_arm(row, "cross", row)
        for key in ("diagonal", "own"):
            with self.assertRaises(ValueError):
                check_arm(dict(row, **{key: 1}), "cross", row)
        row["edits"]["relation"]["flips"] = 191
        with self.assertRaises(ValueError):
            check_arm(row, "cross", row)

    def test_registered_crossing(self):
        import json

        from sss.records import file_sha256
        from tools.residual.reader_binding import references
        from tools.residual.reader_crossing import check
        from tools.residual.reader_exchange import ROOT

        path = ROOT/"crossing1.json"
        self.assertEqual(file_sha256(path), "56b9498ea60286ed476564e8c5d3ffdfec5e0e39f30b5e8a22f8963dcaa45fd8")
        data, refs = json.loads(path.read_bytes()), references()
        for i, (row, ref) in enumerate(zip(data, refs, strict=True)):
            self.assertEqual(check(row, ref), dict(eligible=i in (2, 4), passes=False))
            self.assertEqual(row["scores"]["cross"]["groups"], 0)
        for i, expected in ((2, [162, 8]), (4, [171, 0])):
            pairs = data[i]["scores"]["cross"]["edits"]
            self.assertEqual([pairs[k]["both"] for k in ("key", "relation")], expected)
        with self.assertRaises(ValueError):
            check(data[2], refs[4])
        data[2]["scores"]["same"]["answers"] -= 1
        with self.assertRaises(ValueError):
            check(data[2], refs[2])
