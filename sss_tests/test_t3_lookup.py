"""Independently parse each rendered lookup rather than reusing its generator."""

import unittest

from sss.suites.ascii_school.chat import END_TURN, EOM, USER
from sss.suites.ascii_school.t3_lookup import lookup_panel
from tools.residual.t3_receipt import paired


def solve(tokens):
    start = tokens.index(USER) + 1
    header, *lines = tokens[start:tokens.index(EOM, start)].decode("ascii").splitlines()
    key = header.split(" next to ")[1].split(".")[0]
    table = dict(line.split("=", 1) for line in lines)
    if len(lines) != 6 or len(table) != 6 or len({v[0] for v in table.values()}) != 6:
        raise ValueError("Ambiguous table")
    return key, table


class Lookup(unittest.TestCase):
    def test_interventions(self):
        with self.assertRaises(ValueError):
            lookup_panel("blind", False)
        plain = lookup_panel("validation", False)
        declared = lookup_panel("validation", True)
        self.assertEqual(len(plain), 36)
        for i in range(0, len(plain), 6):
            key, table = solve(plain[i][0])
            self.assertEqual(list(table).index(key), i//6)
            for j in range(6):
                tokens, mask = plain[i+j]
                q, t = solve(tokens)
                self.assertEqual((q, t), solve(declared[i+j][0]))
                self.assertEqual(tokens[-7:], t[q].encode("ascii") + bytes([END_TURN]))
                self.assertEqual(sum(mask), 7)
                self.assertEqual(t[q] != table[key], j in (1, 2))
                self.assertCountEqual(t.values(), table.values())
                if j == 1:
                    self.assertEqual(t, table)
                if j == 2:
                    other, _ = solve(plain[i+1][0])
                    self.assertEqual(t[q], table[other])
                if j == 3:
                    self.assertEqual(t, table)
                    self.assertNotEqual(list(t), list(table))
                if j == 4:
                    self.assertTrue(t.keys().isdisjoint(table))
                if j == 5:
                    self.assertEqual(sum(t[k] != v for k, v in table.items()), 2)

    def test_paired_resampling_keeps_families_aligned(self):
        a = [1, -1]*9
        result = paired([a, [-x for x in a], [0]*18])
        self.assertEqual(result["interval"], [0, 0])
        with self.assertRaises(ValueError):
            paired([a, a, a[:-1]])
