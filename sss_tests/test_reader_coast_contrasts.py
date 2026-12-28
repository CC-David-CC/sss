"""Matched starts, step clocks, displacement and signed differences with fictional branches."""

from copy import deepcopy
from itertools import combinations
import unittest

from sss_tests.test_reader_coast_verify import example
from tools.residual.reader_coast_contrasts import (
    ARMS, N, QUESTIONS, SEEDS, SIZES, START, contrasts, differences, effect,
    match, motion, recorded, tables,
)


def fake():
    return {s: dict(example()[0], seed=s) for s in SEEDS}


class CoastContrasts(unittest.TestCase):
    def test_each_direction_on_distinct_memberships(self):
        counts = {s: set(range(i, 3*i+9)) for i, s in enumerate(ARMS)}
        for a, b in combinations(ARMS, 2):
            left, right = counts[a], counts[b]
            r = dict(kept=len(left & right), lost=len(left-right), gained=len(right-left))
            pair = match(r, len(left), len(right))
            for new, old in ((a, b), (b, a)):
                x, y, rev = recorded(new, old)
                self.assertEqual((x, y), (a, b))
                c = effect(pair, rev)
                self.assertEqual(c["net"], len(counts[new])-len(counts[old]))
                self.assertEqual(c["lost"], len(counts[old]-counts[new]))
                self.assertEqual(c["gained"], len(counts[new]-counts[old]))

    def test_no_motion_on_frozen_and_no_effect_in_scores(self):
        data = fake()
        out = tables(data)
        self.assertEqual({k: len(v) for k, v in out.items()}, SIZES)
        self.assertEqual(len(QUESTIONS), 7)
        self.assertTrue(all(row["common"] == 0 and row["ties"] == 6 for row in out["signs"]))
        self.assertTrue(all(row["kept"] == N for row in out["effects"]))
        self.assertEqual(len(set(row["contrast"] for row in out["effects"])), 7)
        for r in out["motion"]:
            t = r["offset"]
            self.assertEqual(r["backward"], t)
            self.assertEqual(r["current_gradients_used"]+r["explicit_zero_steps"], r["steps"])
            if r["arm"] == "frozen":
                self.assertEqual((r["opt_step"], r["steps"], r["relative"]), (START, 0, 0))
            else:
                self.assertEqual(r["opt_step"], t if r["arm"] == "reset" else START+t)
                self.assertEqual(r["current_gradients_used"], 0 if r["arm"] in ("coast", "decay") else t)

    def test_first_cost_is_negative_when_coasting_loses_starts(self):
        # Eight of the starts fail only in coast. Four remain lost after answering.
        sets = {a: set(range(N)) for a in ARMS}
        sets["coast"] -= set(range(8))
        sets["answer"] -= set(range(4))
        rows = []
        for s in SEEDS:
            for key in contrasts():
                x, y = sets[key["before"]], sets[key["after"]]
                if key["offset"] == 0:
                    x = y = set(range(N))
                counts = match(dict(kept=len(x & y), lost=len(x-y), gained=len(y-x)), len(x), len(y))
                rows.append(dict(seed=s, **key, **counts))
        _, signs = differences(rows)
        samples = {r["contrast"]: r["low"] for r in signs if r["metric"] == "path" and r["offset"] == 8}
        self.assertEqual(samples["coast_minus_decay"], -8)
        self.assertEqual(samples["decay_minus_frozen"], 0)
        self.assertEqual(samples["answer_minus_coast"], 4)
        self.assertEqual(samples["reset_minus_answer"], 4)
        with self.assertRaises(ValueError):
            differences(rows[:-1])

    def test_invalid_counts_and_timeline(self):
        data = fake()
        report = data[7612]
        for arm, index, change in (("answer", 0, {"relative": 0.03}), ("frozen", 1, {"displacement": 1.}),
                                   ("coast", 1, {"opt_step": 1}), ("reset", 1, {"opt_step": START+1}),
                                   ("decay", 1, {"step": START}), ("no_first", 4, {"offset": 8})):
            part = deepcopy(report["arms"][arm])
            part["rows"][index].update(change)
            with self.assertRaises(ValueError):
                list(motion(7612, arm, part, report["parent_norm"]))
        with self.assertRaises(ValueError):
            recorded("coast", "coast")
        report["pairs"][0]["gained"] = 1
        with self.assertRaises(ValueError):
            tables(data)
        with self.assertRaises(ValueError):
            tables({7612: report})

    def test_impossible_equal_totals(self):
        p = dict(start=3, end=3, gained=1, lost=0, kept=2, neither=N-4)
        with self.assertRaises(ValueError):
            effect(p, True)
