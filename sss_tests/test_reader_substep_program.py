import unittest
from itertools import product

from tools.residual.reader_substeps_program import joint, retained


class ProgramBounds(unittest.TestCase):
    def test_all_nested_sets(self):
        # Each entry is absent, original only, key, order, both or all six.
        for n in range(1, 6):
            for rows in product(range(6), repeat=n):
                exact = sum(v > 0 for v in rows)
                k = sum(v in (2, 4, 5) for v in rows)
                o = sum(v >= 3 for v in rows)
                six = rows.count(5)
                both = sum(v >= 4 for v in rows)
                lo, hi = joint(n, exact, k, o, six)
                self.assertLessEqual(lo, both)
                self.assertGreaterEqual(hi, both)

    def test_joint_pairs_need_not_be_observed_together(self):
        self.assertEqual(joint(10, 8, 5, 4, 0), (1, 4))
        self.assertEqual(joint(10, 8, 5, 4, 3), (3, 4))
        self.assertEqual(joint(10, 6, 6, 4, 1), (4, 4))
        for args in ((8, 10, 3, 4, 2), (8, 7, 5, 4, 5), (8, 5, 4, 6, 1), (8, 5, True, 2, 0)):
            with self.assertRaises(ValueError):
                joint(*args)

    def test_two_checkpoint_containment(self):
        # Each group can pass neither criterion, three views, or all six.
        # Enumerate the observed extrema independently from the formula.
        n = 4
        masks = list(product(range(3), repeat=n))
        cases = {}
        for a, b in product(masks, repeat=2):
            pair = tuple(zip(a, b, strict=True))
            k = (n-a.count(0), n-b.count(0), a.count(2), b.count(2), pair.count((2, 2)))
            cases.setdefault(k, set()).add(sum(bool(x and y) for x, y in pair))
        for (a, b, x, y, z), observed in cases.items():
            self.assertEqual(retained(n, (a, a), (b, b), x, y, z), (min(observed), max(observed)))
        self.assertEqual(retained(10, (5, 6), (5, 7), 5, 5, 0), (0, 3))
        self.assertEqual(retained(10, (8, 10), (9, 9), 3, 2, 1), (7, 9))
        with self.assertRaises(ValueError):
            retained(10, (7, 8), (9, 9), 7, 9, 5)

    def test_reconstructed_reordering_against_direct_counts(self):
        from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, views
        from sss.suites.ascii_school.reader_substeps import panels
        from tools.residual.reader_substeps_program import census, reordered

        pair = panels()["fresh"][0]
        n = census([pair])
        for mode in ("solver", "fixed_order", "wrong_order", "mixed"):
            def answer(r):
                ordered = r.table == pair[0]
                good = {"solver": True, "fixed_order": ordered, "wrong_order": not ordered,
                        "mixed": (r.key + sum(r.ops) + int(ordered)) % 3 == 0}[mode]
                return r.answer() if good else -1

            totals, scores = [], []
            for omitted in (False, True):
                items = [views(pair, key, ops) for ops in PROGRAMS if (ops == OMIT) == omitted for key in KEYS]
                hits = [{k: answer(r) == r.answer() for k, r in g.items()} for g in items]
                totals.extend((h["original"], h["order"]) for h in hits)
                scores.append(dict(
                    exact=sum(h["original"] for h in hits), strict=sum(all(h.values()) for h in hits),
                    common=dict(families=len(items), exact=sum(sum(h.values()) for h in hits)),
                    edits={k: dict(both=sum(h["original"] and h[k] for h in hits),
                                   flips=sum(answer(g["original"]) != answer(g[k]) for g in items))
                           for k in ("key", "order")}))
            self.assertEqual(reordered(*scores, n), (sum(x for x, y in totals), sum(y for x, y in totals),
                                                     totals.count((True, True)), totals.count((True, False)),
                                                     totals.count((False, True))))


class RecordedProgram(unittest.TestCase):
    def test_tables_and_order_effect(self):
        from tools.residual.reader_substeps_fields import ROOT
        from tools.residual.reader_substeps_program import report

        tables = report(73728)
        body = (ROOT/"PROGRAM-73728.md").read_text()
        for value in tables.values():
            self.assertIn(value, body)
        self.assertIn("|practice|7613|73728|3072|1905|407|319|1586|88|", tables["reorder"])
        self.assertIn("|7614|familiar|73728|1670|1613|1626|1569–1613|", tables["fresh"])
        self.assertIn("|7612|omitted|73728|1|0|0|0|", tables["fresh"])
