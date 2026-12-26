from dataclasses import replace
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_relay import DEPTHS, EDITS, disjoint, fresh, items, programs


class Relay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graphs = fresh()
        cls.bank = items(cls.graphs)

    def test_unchanged_addresses(self):
        self.assertEqual(len(self.bank), 4608)
        self.assertEqual(digest([e.tokens() for e in self.bank.values()]),
                         "9fa85162abef97e25cea58ede5871ea68ba40ad1d504eaa805b9726cbc2dae25")
        for (g, order, rel, k), e in self.bank.items():
            if order < 2:
                other = self.bank[g, order+2, rel, k]
                self.assertEqual(e.support(), other.support())
                self.assertEqual(e.query, other.query)
                self.assertNotEqual(e.value, other.value)
        with self.assertRaises(ValueError):
            disjoint(self.graphs, b"")

    def test_two_oracles(self):
        for d in DEPTHS:
            groups = list(programs(self.bank, d))
            self.assertEqual(len(groups), 576)
            for group in groups:
                self.assertEqual(tuple(group), EDITS)
                _, a, p = group["original"]
                _, b, q = group["payload"]
                self.assertEqual(a[1:], b[1:])
                self.assertTrue(all(x != y for x, y in zip(p, q, strict=True)))
        bank = self.bank.copy()
        bank[0, 2, 0, 0] = replace(bank[0, 2, 0, 0], value=0)
        with self.assertRaises(ValueError):
            next(programs(bank, 1))

    def test_position_of_failure(self):
        from sss.suites.ascii_school.reader_chain import reference
        from sss.suites.ascii_school.reader_relay import evaluate

        oracle = reference(self.bank)
        lost = dict.fromkeys(oracle)
        wrong = {k: (y+1) % 12 for k, y in oracle.items()}
        for d in (2, 3):
            cases = list(programs(self.bank, d))
            ok, flags = evaluate(cases, (oracle, oracle), d)
            self.assertEqual(sum(flags), 576)
            self.assertEqual(ok["controls"]["teacher"]["strict"], 576)
            for key in ("shift", "shuffle", "zero", "constant", "passthrough", "wrong"):
                self.assertEqual(ok["controls"][key]["strict"], 0)
            for i, readers in enumerate(((lost, oracle), (oracle, lost))):
                result, flags = evaluate(cases, readers, d)
                self.assertEqual(result["first_error"][i], 576)
                self.assertEqual(result["malformed"], 576)
                self.assertFalse(any(flags))
            result, _ = evaluate(cases, (wrong, oracle), d)
            self.assertEqual(result["controls"]["teacher"]["strict"], 576 if d == 2 else 0)
            self.assertEqual(result["first_error"][0], 576)

    def test_paired_audit(self):
        from sss.suites.ascii_school.reader_chain import reference
        from sss.suites.ascii_school.reader_relay import evaluate
        from tools.residual.reader_relay import check_row

        oracle = reference(self.bank)
        cases = list(programs(self.bank, 2))
        ok, _ = evaluate(cases, (oracle, oracle), 2)
        bad, _ = evaluate(cases, (oracle, dict.fromkeys(oracle)), 2)
        ok.update(first="a", second="a", held=576, gained=0, lost=0, change=dict(delta=0, low=0, high=0))
        bad.update(first="a", second="b", held=0, gained=0, lost=576,
                   change=dict(delta=-576, low=-576, high=-576))
        check_row(ok, ok)
        check_row(bad, ok)
        for edit in (dict(lost=0), dict(first_error=[0, 575]), dict(recovered=1),
                     dict(second="a"), dict(controls=ok["controls"] | {"wrong": ok["free"]})):
            with self.assertRaises(ValueError):
                check_row(bad | edit, ok)
