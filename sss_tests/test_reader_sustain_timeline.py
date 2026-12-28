"""Fictional starts for the two clocks and interface comparisons."""

from collections import Counter
from copy import deepcopy
from itertools import combinations, product
from random import Random
import unittest

from sss_tests.test_reader_signal_verify import example
from tools.residual.reader_sustain_timeline import (
    ANCHORS, ARMS, CUT, HISTORIES, JOINT, METRICS, N, OFFSETS, SEEDS, SIZES, SPLITS,
    START, decisions, nested, sparse, tables, trajectory,
)


def histogram(groups):
    masks = [sum(1 << j for j, starts in enumerate(groups) if i in starts) for i in range(N)]
    return [list(v) for v in sorted(Counter(masks).items())]


def pair(first, second):
    return dict(kept=len(first & second), lost=len(first-second), gained=len(second-first))


def fixture():
    """All two-call paths pass. Combined BA uses a different moving set per arm."""
    ref = example()[0]["arms"]["answer"]["rows"][1]
    full = set(range(N))
    starts = {}
    arms = {}
    for i, a in enumerate(ARMS):
        rows = []
        for j, t in enumerate(OFFSETS):
            native = {}
            for p in SPLITS:
                reg = {(k+i*j) % N for k in range(16+i*j)}
                strict = {k for k in reg if k % 2 == 1}
                for m in METRICS:
                    starts[a, p, t, m] = {"BA": reg, "BA_strict": strict}.get(m, full)
                v = {k: dict(r, strict=N) for k, r in ref["native"][p].items()}
                v["BA"] = dict(n=N, exact=len(reg), strict=len(strict))
                native[p] = v
            rows.append(dict(ref, native=native, offset=t, step=START+t))
        arms[a] = dict(rows=rows)
    pairs = [dict(before=a, after=b, panel=p, metric=m, offset=t,
                  **pair(starts[a, p, t, m], starts[b, p, t, m]))
             for (a, b), p, t, m in product(combinations(ARMS, 2), SPLITS, OFFSETS, METRICS)]
    joint = [dict(arm=a, panel=p, external=x, native=y, offset=t,
                  **pair(starts[a, p, t, x], starts[a, p, t, y]))
             for a, p, t, (x, y) in product(ARMS, SPLITS, OFFSETS, JOINT)]
    histories = [dict(arm=a, panel=p, metric=m,
                      counts=histogram([starts[a, p, t, m] for t in OFFSETS]))
                 for a, p, m in product(ARMS, SPLITS, METRICS)]
    both = [dict(arm=a, panel=p, external=x, native=y,
                 counts=histogram([starts[a, p, t, x] & starts[a, p, t, y] for t in OFFSETS]))
            for a, p, (x, y) in product(ARMS, SPLITS, JOINT)]
    return {s: dict(seed=s, arms=arms, histories=histories, cohistories=both, pairs=pairs, joint=joint)
            for s in SEEDS}


def pick(rows, **key):
    one, = [r for r in rows if all(r[k] == v for k, v in key.items())]
    return one


class Histories(unittest.TestCase):
    def test_moving_sets_against_individual_memberships(self):
        rng = Random(431)
        world = set(range(N))
        for trial in range(12):
            groups = [set(rng.sample(range(N), rng.randint(0, N))) for _ in OFFSETS]
            counts = histogram(groups)
            for start in ANCHORS:
                observed = []
                for r in trajectory(counts, start):
                    current = groups[OFFSETS.index(r["offset"])]
                    if observed:
                        prior = observed[-1]
                        self.assertEqual(pair(prior, current), {k: r[k] for k in ("kept", "lost", "gained")})
                        self.assertEqual(r["first_pass"], len(current-set.union(*observed)))
                        self.assertEqual(r["first_loss"], len(set.intersection(*observed)-current))
                    else:
                        self.assertTrue(all(r[k] is None for k in ("kept", "lost", "gained", "first_pass", "first_loss")))
                    observed.append(current)
                    all_pass = set.intersection(*observed)
                    any_pass = set.union(*observed)
                    initial = observed[0]
                    expected = dict(correct=current, baseline=initial, protected=all_pass,
                                    returned=(current & initial)-all_pass, acquired=current-initial,
                                    missing=any_pass-current, never=world-any_pass,
                                    shared=initial & current, dropped=initial-current)
                    self.assertEqual({k: r[k] for k in expected}, {k: len(x) for k, x in expected.items()})

    def test_information_after_a_reading_cannot_change_its_score(self):
        for anchor in ANCHORS:
            for i, t in enumerate(OFFSETS):
                if t < anchor:
                    continue
                a = list(trajectory([[65535, N]], anchor))
                b = list(trajectory([[(2 << i)-1, N]], anchor))
                n = i-OFFSETS.index(anchor)+1
                self.assertEqual(a[:n], b[:n])

    def test_reanchoring_resets_only_the_observation_window(self):
        # Start with success, fail once before withdrawal, then pass everywhere.
        bins = [[65533, N]]
        self.assertEqual(list(trajectory(bins, 0))[-1]["returned"], N)
        self.assertEqual(list(trajectory(bins, CUT))[-1]["protected"], N)
        # A miss exactly at the boundary belongs to both clocks.
        bins = [[65535 ^ (1 << OFFSETS.index(CUT)), N]]
        self.assertEqual(list(trajectory(bins, 0))[-1]["returned"], N)
        self.assertEqual(list(trajectory(bins, CUT))[-1]["acquired"], N)

    def test_sparse_input(self):
        for bad in (None, [], [[-1, N]], [[True, N]], [[65536, N]], [[0, N-1]], [[7, N+1]], [[1, N], [2, 0]],
                    [[1, 48], [1, 48]], [[1, True], [2, N-1]], [[2, 1], [1, N-1]], [[1, 2, N]], [1]):
            with self.assertRaises(ValueError):
                sparse(bad)
        with self.assertRaises(ValueError):
            list(trajectory([[0, N]], 8))

    def test_overlap_constraints(self):
        v = dict.fromkeys(HISTORIES, 72)
        for metric, value in (("both", 47), ("path", 47), ("both_strict", 73),
                              ("strict", 73), ("AA_strict", 73), ("BA", 71)):
            with self.assertRaises(ValueError):
                nested({**v, metric: value})


class Comparisons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixture()
        cls.out = tables(cls.data)

    def test_complete_counts_and_signed_differences(self):
        self.assertEqual({k: len(v) for k, v in self.out.items()}, SIZES)
        where = dict(panel="fresh", offset=6144, seed=7612)
        overlap = pick(self.out["joint"], **where, arm="target", external="path")
        self.assertEqual((overlap["both"], overlap["external_only"], overlap["native_only"]), (31, 65, 0))
        for i, contrast in ((15, "target_minus_sham"), (30, "swap_minus_sham"), (-15, "target_minus_swap")):
            row = pick(self.out["effects"], **where, metric="BA", contrast=contrast)
            self.assertEqual(row["net"], i)
            self.assertEqual(i, row["gained"]-row["lost"])
        r = pick(self.out["series"], **where, arm="sham")
        self.assertEqual((r["composition_examples"], r["field_evaluated"], r["field_applied"]), (49152, 24576, 0))

    def test_exported_histories_match_independent_fixture(self):
        from tools.residual.reader_sustain_join import combine

        grids = {}
        for i, a in enumerate(ARMS):
            groups = {}
            for j, t in enumerate(OFFSETS):
                for p, m in product(SPLITS, METRICS):
                    def hit(k):
                        if m not in ("BA", "BA_strict"):
                            return True
                        return (k-i*j) % N < 16+i*j and (m == "BA" or k % 2 == 1)

                    groups[t, p, m] = bytes(map(hit, range(N)))
            grids[a] = groups
        exported = combine(grids)
        expected = self.data[SEEDS[0]]
        for key, values in exported.items():
            self.assertCountEqual(values, expected[key])

    def test_missing_and_contradictory_cells(self):
        for table in ("joint", "pairs", "histories", "cohistories"):
            data = deepcopy(self.data)
            a = data[7614][table]
            a[-1] = a[0]
            with self.assertRaises(ValueError):
                tables(data)
        for field in ("histories", "cohistories"):
            data = deepcopy(self.data)
            data[7613][field][-1]["counts"] = [[0, N]]
            with self.assertRaises(ValueError):
                tables(data)
        data = deepcopy(self.data)
        data[7612]["pairs"][0]["lost"] = 1
        with self.assertRaises(ValueError):
            tables(data)

    def test_continuity_is_required_even_with_high_final_accuracy(self):
        history = [dict(r) for r in self.out["history"]]
        for r in history:
            if r["anchor"] == CUT and r["metric"] in ("path", "strict"):
                r["protected"] = r["correct"] = 30 if r["arm"] == "target" else 29
        lead, _ = decisions(history)
        self.assertTrue(all(r["sustained"] for r in lead if r["interface"] == "external"))
        target = pick(history, seed=7614, panel="fresh", anchor=CUT, offset=6144, arm="target", metric="strict")
        target["protected"] = 29
        lead, _ = decisions(history)
        current = [r for r in lead if r["interface"] == "external"]
        self.assertFalse(any(r["sustained"] for r in current))
        self.assertEqual([r["passed"] for r in current], [1, 1, 1, 0])

    def test_late_rise_requires_same_starts_above_high_water(self):
        history = [dict(r) for r in self.out["history"]]
        for r in history:
            if r["metric"] != "BA_strict" or r["arm"] != "target" or r["anchor"]:
                continue
            r["correct"] = {3200: 50, 3584: 54, 4608: 53, 6144: 52}.get(r["offset"], 10)
            if r["offset"] == 6144:
                r["kept"] = 51
        def subset():
            return [r for r in decisions(history)[1] if r["interface"] == "native" and r["arm"] == "target"]
        self.assertTrue(all(r["all_six"] for r in subset()))
        pick(history, seed=7612, panel="validation", anchor=0, arm="target",
             offset=6144, metric="BA_strict")["kept"] = 50
        self.assertFalse(any(r["all_six"] for r in subset()))
        self.assertEqual(sum(r["passed"] for r in subset()), 5)
