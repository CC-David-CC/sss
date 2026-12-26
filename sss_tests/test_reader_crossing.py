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
