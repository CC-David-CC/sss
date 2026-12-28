"""Exhaustively test output accounting on three starts, then check time direction."""

from itertools import combinations_with_replacement, product
import unittest

from tools.residual.reader_switch_timeline import (
    METRICS, N, OFFSETS, PANELS, SEEDS, bracket, components, decomposition, partition, paths, timings,
)
from sss_tests.test_reader_switch_early import panel


def possible(count):
    # Bits encode legality of the free answer, identity of the best key,
    # emission of a stop after the free answer and after the restricted one.
    atoms = [(a, b, c, d) for a, b, c, d in product((0, 1), repeat=4) if not a or c == d]
    for cases in combinations_with_replacement(atoms, count):
        full = dict(in_range=sum(a for a, b, c, d in cases), correct=sum(a*b for a, b, c, d in cases),
                    stop=sum(c for a, b, c, d in cases), exact=sum(a*b*c for a, b, c, d in cases))
        keys = dict(in_range=count, correct=sum(b for a, b, c, d in cases),
                    stop=sum(d for a, b, c, d in cases), exact=sum(b*d for a, b, c, d in cases))
        yield dict(n=count, full=full, keys=keys), cases


def readings():
    for seed, split, k in product(SEEDS, PANELS, OFFSETS):
        hits = N if k == 0 or (seed, split) == (7613, "validation") else N-1
        yield dict(seed=seed, panel=split, offset=k, **dict.fromkeys(METRICS, hits))


class Timeline(unittest.TestCase):
    def test_all_pairs_of_valid_decoder_counts(self):
        # Each marginal can be valid on its own while the two violate
        # the same-decision constraint on legal responses.
        def code(row):
            return tuple(sorted(row.items()))
        valid = {(code(d["full"]), code(d["keys"])) for d, _ in possible(3)}
        pairs = product({a for a, _ in valid}, {b for _, b in valid})
        for a, b in pairs:
            data = dict(n=3, full=dict(a), keys=dict(b))
            if (a, b) in valid:
                self.assertEqual(sum(partition(data).values()), 3)
            else:
                with self.assertRaises(ValueError):
                    partition(data)

    def test_symbols_and_regenerated_stops(self):
        for data, cases in possible(3):
            bins = partition(data)
            expected = dict.fromkeys(bins, 0)
            for legal, right, original_stop, new_stop in cases:
                if not right:
                    key = "legal_wrong" if legal else "outside_wrong"
                elif legal:
                    key = "returned" if original_stop else "legal_missing_stop"
                else:
                    key = "recovered" if new_stop else "outside_missing_stop"
                expected[key] += 1
            self.assertEqual(bins, expected)

    def test_marginal_counts_can_hide_drift(self):
        for edits in (dict(stop=1), dict(correct=1), dict(exact=1), dict(in_range=False)):
            data = dict(in_range=N, correct=0, stop=0, exact=0)
            with self.assertRaises(ValueError):
                partition(dict(n=N, full=data, keys=dict(data, **edits)))

    def test_sampling(self):
        self.assertEqual(bracket([94, 94, 95, 90, 88, 89, 94, 93]),
                         dict(initial=94, previous=8, first_below=32, first_rise_after=512,
                              back_to_initial=1536, final=93, net=-1))
        self.assertIsNone(bracket([0]*8)["first_below"])
        self.assertEqual(bracket([96]+[0]*7)["previous"], 0)
        self.assertIsNone(bracket([96]+[0]*7)["back_to_initial"])
        for bad in ([96]*7, [96]*9, [True]*8, [97]*8):
            with self.assertRaises(ValueError):
                bracket(bad)

    def test_controlled_calls(self):
        observed = panel("fresh", True)
        result = components(observed)
        self.assertEqual((result["direct_path"], result["toggled_path"]), (N, 0))
        row = decomposition(observed["operations"]["B"])
        self.assertEqual((row["conflict"], row["stopped_delta_fixed"]), (87, 88))
        first = list(paths(observed))
        self.assertEqual(len(first), 24)
        self.assertTrue(all(p["original_kept"] is None for p in first))
        later = list(paths(panel("fresh", False)))
        self.assertTrue(all(p["original_kept"] == p["both"] for p in later))
        self.assertTrue(all(p["strict_lost"] == 0 for p in later))
        observed["programs"]["BA"]["arms"]["self_full"]["both"] -= 1
        with self.assertRaises(ValueError):
            components(observed)

    def test_recovered_key_needs_its_own_stop(self):
        free = dict(in_range=12, correct=10, stop=96, exact=10)
        keys = dict(in_range=96, correct=80, stop=90, exact=74)
        result = partition(dict(n=N, full=free, keys=keys))
        self.assertEqual(result, dict(returned=10, legal_missing_stop=0, legal_wrong=2,
                                      recovered=64, outside_missing_stop=6, outside_wrong=14))

    def test_signs_require_every_seed_and_panel(self):
        rows = list(readings())
        data = timings(reversed(rows))
        self.assertEqual(data, timings(rows))
        first = data["signs"][0]
        self.assertEqual((first["down"], first["ties"], first["shared_down"]), (5, 1, 0))
        for row in rows:
            if row["offset"] == 1:
                row["b_returned"] = 91
        result = timings(rows)
        votes = [s for s in result["signs"] if s["metric"] == "b_returned"]
        self.assertEqual([q["shared_down"] for q in votes], [1, 1]+[0]*12)
        self.assertEqual([q["shared_up"] for q in votes], [0, 0, 1]+[0]*11)
        for changed in (rows[1:], rows+rows[:1], [dict(rows[0], offset=3), *rows[1:]]):
            with self.assertRaises(ValueError):
                timings(changed)
