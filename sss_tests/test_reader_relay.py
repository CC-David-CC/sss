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
