"""Exercise the switch edit decomposition without any replay data."""

from itertools import product
import unittest

from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, tables, views
from sss_tests.test_reader_switch_early import panel
from tools.residual.reader_switch_pairs import ARMS, EDITS, N, paired, partition


class Pairs(unittest.TestCase):
    def test_edit_maps_on_practice(self):
        for pair in tables()["practice"][:2]:
            for ops in PROGRAMS:
                groups = [views(pair, k, ops) for k in KEYS]
                for name in EDITS:
                    edited = [g[name] for g in groups]
                    self.assertEqual(sorted(q.key for q in edited), list(KEYS))
                    for g, q in zip(groups, edited):
                        if name in ("first", "second", "alternative"):
                            self.assertEqual(views(pair, q.key, q.ops)[name], g["original"])

    def test_every_single_pair(self):
        for name, ok, flip, hit, path in product(EDITS, range(2), range(2), range(2), range(2)):
            row = dict(accepted=ok, flips=flip, accepted_flips=flip*ok, both=hit, path_both=path)
            expected = flip == (name not in ("alternative", "order"))
            if path > hit or hit and (not expected or not ok):
                with self.assertRaises(ValueError):
                    partition(name, row, 1)
                continue
            label = ("rejected" if not ok else "opposite" if not expected else
                     "paths" if path else "finals_only" if hit else "behavior_only")
            self.assertEqual([k for k, v in partition(name, row, 1).items() if v], [label])

    def test_perfect_and_wrong(self):
        programs = panel("fresh", True)["programs"]
        for arm in ARMS:
            records = list(paired(programs, "BA", arm))
            self.assertEqual(len(records), 5)
            for r in records:
                k = "behavior_only" if arm in ("swap", "toggled") else "paths"
                self.assertEqual(r[k], N)

    def test_corrupt_marginals(self):
        for change in ("alternative", "first", "second", "order", "path_strict", "acceptance"):
            programs = panel("fresh", True)["programs"]
            a = programs["BA"]["arms"]["self_full"]
            if change == "order":
                a["common"]["exact"] -= 1
            elif change == "path_strict":
                a["path_strict"] -= 1
            elif change == "acceptance":
                a["edits"]["key"]["accepted_flips"] -= 1
            else:
                dest = "BB" if change == "second" else "AA"
                programs[dest]["arms"]["self_full"]["edits"][change]["flips"] ^= 1
            with self.assertRaises(ValueError):
                list(paired(programs, "BA", "self_full"))
