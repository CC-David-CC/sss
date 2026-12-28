"""Negative controls for frozen paths, paired masks and the two decisions."""

from copy import deepcopy
import unittest

from tools.residual.reader_key_verify import N, arm, check_change, position, transition


def key_control():
    hit = dict(in_range=N, correct=N, exact=N, stop=N)
    choices = dict(key=N, destination=0)
    return dict(n=N, fixed=48, shifted=0, shifted_stopped=0, row=N, key_ties=0, type_ties=0,
                identity_margin=1., type_margin=1., full=hit.copy(), keys=hit.copy(),
                beats_symbol=True, beats_stopped=True,
                conflict=dict(n=N, full=choices.copy(), keys=choices.copy()))


def stopped_paths():
    edits = {}
    for label in ("first", "key", "second", "order", "alternative"):
        flips = N if label in ("first", "key", "second") else 0
        edits[label] = dict(flips=flips, accepted=N, accepted_flips=flips, both=N, path_both=N)
    common = dict(families=N, complete=N, total=6*N, exact=6*N, constant=0,
                  distinct=12, most_common=N//2,
                  relevant=dict(pairs=3*N, both=3*N, flips=3*N),
                  nuisance=dict(pairs=2*N, both=2*N, flips=0))
    return dict(n=N, first=N, valid=N, both=N, exact=N, stop=N, strict=N,
                path_strict=N, follows_swap=0, final_only=0, common=common, edits=edits)


class FrozenPaths(unittest.TestCase):
    def test_matched_not_marginal(self):
        a = [1, 0, 0, 1]+[0]*(N-4)
        b = [0, 1, 0, 1]+[0]*(N-4)
        self.assertEqual(transition(a, b, 2, 2), dict(kept=1, gained=1, lost=1))
        self.assertEqual(transition(a, a, 2, 2), dict(kept=2, gained=0, lost=0))
        for bad in (a[:-1], [True]+a[1:], [2]+a[1:], b[::-1]+a):
            with self.assertRaises(ValueError):
                transition(a, bad, 2, 2)
        with self.assertRaises(ValueError):
            transition(a, b, 2, 3)

    def test_retention_has_a_common_universe(self):
        check_change(dict(kept=1, gained=1, lost=N-2), N-1, 2)
        with self.assertRaises(ValueError):
            check_change(dict(kept=0, gained=2, lost=N-1), N-1, 2)

    def test_symbol_and_stopped_decisions(self):
        r = key_control()
        position("self", r)
        position("row", r)
        with self.assertRaises(ValueError):
            position("wrong", r)
        r["full"].update(in_range=0, correct=0, exact=0)
        r["conflict"]["full"]["key"] = 0
        r["keys"].update(exact=48, stop=48)
        r["conflict"]["keys"]["key"] = 48
        r["beats_stopped"] = False
        position("self", r)
        with self.assertRaises(ValueError):
            position("self", dict(r, beats_stopped=True))
        with self.assertRaises(ValueError):
            position("self", dict(r, type_margin=float("nan")))

    def test_different_first_and_final_counts(self):
        sample = stopped_paths()
        arm(sample)
        for key in ("valid", "first", "exact", "both"):
            with self.assertRaises(ValueError):
                arm(dict(sample, **{key: N-1}))
        for key in ("final_only", "follows_swap"):
            with self.assertRaises(ValueError):
                arm(dict(sample, **{key: 1}))
        changed = deepcopy(sample)
        changed["edits"]["order"]["path_both"] -= 1
        with self.assertRaises(ValueError):
            arm(changed)
        with self.assertRaises(ValueError):
            arm(dict(sample, groups=[1]*N))
