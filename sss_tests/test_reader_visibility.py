"""Counterfactual second addresses at unchanged candidate rows."""

from dataclasses import replace
from itertools import permutations
import unittest

from sss.suites.ascii_school.reader_visibility import (
    Contrast, PROGRAMS, TABLES, cases, contrast, supplied,
)
from tools.residual.reader_visibility import audit


class Contrasts(unittest.TestCase):
    def test_audit(self):
        out = audit()
        self.assertEqual(out["input_sha256"], "ec70241fc906f03657bd551556d08609690d1f4f478c8d0ddc112d8e7f23f3d6")
        by = out["by_program"]
        self.assertEqual(list(by), ["AA", "AB", "BA", "BB"])
        self.assertEqual([r["requests"] for r in by.values()], [1206, 2838, 2825, 1235])
        self.assertEqual(sum(r["singleton"] for r in by.values()), 46)
        for r in by.values():
            self.assertEqual(r["supplied"], r["requests"])
            self.assertEqual(r["repeat"], r["row_ceiling"])
            self.assertEqual(r["groups"], r["row_ceiling"])
            self.assertEqual(r["shifted"], 0)

    def test_nuisance_and_order(self):
        self.assertEqual(len(list(cases(0))), 12*len(PROGRAMS))
        for group in cases(0):
            requests = group.requests
            rotated = Contrast(tuple(replace(r, table=r.table[1:]+r.table[:1]) for r in requests))
            rotated.check()
            self.assertEqual([r.answer() for r in requests], [r.answer() for r in rotated.requests])
            self.assertEqual([(i-1) % 24 for i in group.fixed()], list(rotated.fixed()))
            self.assertTrue(rotated.score([supplied(r) for r in rotated.requests])["complete"])

    def test_fixed_ranking_even_with_competing_rows(self):
        group = next(g for g in cases(0) if 3 <= len(g.requests) <= 5)
        targets = group.fixed()
        for ranks in permutations(targets):
            # Every choice among the fixed candidates has the same best
            # candidate throughout. A changing outside winner can only hurt.
            for mask in range(1 << len(ranks)):
                outside = next(i for i in range(24) if i not in targets)
                picks = [outside if mask & (1 << j) else ranks[0] for j in range(len(ranks))]
                self.assertLessEqual(group.score(picks)["correct"], 1)

    def test_reject_bad_cases(self):
        for invalid in (-1, TABLES, False):
            with self.assertRaises(ValueError):
                list(cases(invalid))
        group = next(g for g in cases(0) if len(g.requests) > 2)
        a, b = group.requests[:2]
        for picks in ([], [False]*len(group.requests), [24]*len(group.requests)):
            with self.assertRaises(ValueError):
                group.score(picks)
        with self.assertRaises(ValueError):
            contrast(a.table, a.key, (0,))
        with self.assertRaises(ValueError):
            Contrast((a, a)).check()
        with self.assertRaises(ValueError):
            Contrast((a, replace(b, key=(b.key+1) % 12))).check()
        with self.assertRaises(ValueError):
            Contrast((a, replace(b, table=b.table[1:]+b.table[:1]))).check()

    def test_example_in_report(self):
        c = next(g for g in cases(0) if g.requests[0].key == 0 and g.requests[0].ops == (1, 0))
        original, changed = c.requests[:2]
        self.assertEqual((original.trace(), original.answer()), ((16, 4), 23))
        self.assertEqual((changed.trace(), changed.answer()), ((16, 1), 19))
        self.assertEqual([original.table[i][0] for i in (4, 1)], [1, 10])
        self.assertTrue(all(a == b for a, b in zip(original.table, changed.table) if a[1] == 12))
