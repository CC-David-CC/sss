"""Positive, negative, tie and matched controls for choosing a prompt spelling."""

from copy import deepcopy
import json
import math
from random import Random
import unittest

from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.structured_teaching import STOP
from tools.residual.reader_prefer import (
    FIELDS, N, NAMES, ROWS, SHIFTS, WIDTH, costs, decisions, measure, rotate, token_cost,
)
from tools.residual.reader_prefer_checks import paired, total, verify_panel
from tools.residual.reader_relabel import measure as relabel, requests


def reference(pairs, direct, renamed):
    """Use the separate RELABEL scorer for the frozen reader and caller comparisons."""
    old = relabel(pairs, direct, renamed)
    native = {}
    for name in NAMES:
        r = old["scores"][name]["direct"]
        native[name] = dict(r, first_row=r["first"], second_row=r["second"], joint=r["both_rows"])
    caller = old["scores"]["BA"]["to_ab"].copy()
    caller["paired"] = {}
    for k in ("exact", "strict"):
        kept = old["kept"]["BA"]["to_ab"][k]
        caller["paired"][k] = dict(kept=kept, gained=caller[k]-kept, lost=native["BA"][k]-kept)
    return native, dict(direct_rows_and_exact=native["BA"]["rows_and_exact"], to_ab=caller)


def fixture(pairs, rule, wrong_stop=False):
    left, right, x, y = [], [], [], []
    ranks = []
    for i, r in enumerate(requests(pairs)):
        direct, renamed, a, b = rule(i//WIDTH, r.key, r.ops)
        ok = r.answer(), STOP
        bad = (ok[0], 0) if wrong_stop else (0, STOP)
        left.append(ok if direct else bad)
        right.append(ok if renamed else bad)
        ranks.append(r.trace())
        x.append(float(a))
        y.append(float(b))
    direct, renamed = (left, ranks, ranks), (right, ranks, ranks)
    return pairs, direct, renamed, x, y, *reference(pairs, direct, renamed)


class Greedy(unittest.TestCase):
    def test_uniform_and_large_margins(self):
        self.assertAlmostEqual(token_cost([0.0]*32, 0), math.log(32))
        self.assertAlmostEqual(token_cost([1000.0]*32, 0), math.log(32))
        self.assertGreater(token_cost([99.0]+[0.0]*31, 0), 0.0)
        self.assertEqual(token_cost([1e10]+[-1e10]*31, 0), 0.0)

    def test_actual_second_token_affects_the_choice(self):
        a, b = [4.0]+[0.0]*31, [0.0, 5.0]+[0.0]*30
        weak = costs([(0, 0)], [a], [[0.0]*32])
        strong = costs([(0, 1)], [a], [b])
        self.assertLess(strong[0], weak[0])
        self.assertEqual(decisions(weak*ROWS, strong*ROWS), (1,)*ROWS)
        self.assertAlmostEqual(strong[0], math.log1p(31*math.exp(-4))+math.log1p(31*math.exp(-5)))

    def test_first_argmax_and_finite_values(self):
        for x, k in (([0.0]*32, 1), ([0.0]*32, True), ([0.0]*31, 0),
                     ([1.0]*31+[math.nan], 0), ([math.inf]*32, 0), ([1]*32, 0)):
            with self.assertRaises(ValueError):
                token_cost(x, k)
        with self.assertRaises(ValueError):
            costs([(0, 0)], [[0.0]*32], [])

    def test_no_hidden_cost_tolerance(self):
        base = [1.0]*ROWS
        other = [0.99, 1.0, 1.0000000000000002]+base[3:]
        self.assertEqual(decisions(base, other)[:3], (1, 0, -1))
        for values in (base[1:], [8.0]*ROWS, [-1.0]*ROWS, [math.nan]*ROWS, [True]*ROWS):
            with self.assertRaises(ValueError):
                decisions(base, values)

    def test_controls_preserve_program_order_and_the_other_axis(self):
        labels = tuple((table, order, op, key) for table in range(8) for order in range(2)
                       for op in range(4) for key in range(12))
        for kind, n in SHIFTS.items():
            for delta in range(1, n+1):
                shifted = rotate(labels, kind, delta)
                self.assertEqual(set(labels), set(shifted))
                for i, (tab, order, op, key) in enumerate(labels):
                    row = (tab+delta) % 8 if kind == "table" else tab
                    k = (key+delta) % 12 if kind == "key" else key
                    self.assertEqual(shifted[i], (row, order, op, k))
        for bad in (0, 8, True):
            with self.assertRaises(ValueError):
                rotate(labels, "table", bad)


class Choice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = panels()["fresh"][:8]

    def test_spelling_bias_alone_looks_like_recovery(self):
        def rule(t, key, ops):
            return ops != (1, 0), ops != (0, 1), int(ops == (1, 0)), int(ops == (0, 1))
        study = measure(*fixture(self.pairs, rule))
        for name in NAMES:
            score = study[name]
            self.assertEqual(score["scores"]["prefer"]["strict"], N)
            self.assertEqual(score["scores"]["prefer"], score["scores"]["to_ab"])
            for rows in score["rotated"].values():
                self.assertTrue(all(v == [N]*4 for v in rows))
        self.assertEqual(paired(study["BA"], "exact", "direct", "prefer"), (0, N, 0))
        self.assertEqual(study["AA"]["scores"]["direct"]["strict"], 0)
        self.assertEqual(study["AB"]["scores"]["reverse"]["exact"], 0)

    def test_confidence_can_be_wrong_on_every_answer(self):
        out = measure(*fixture(self.pairs, lambda *_: (False, True, 0, 1), wrong_stop=True))
        for group in out.values():
            hit = group["scores"]["prefer"]
            self.assertEqual((hit["symbol"], hit["stop"], hit["exact"]), (N, 0, 0))
            self.assertEqual(paired(group, "strict", "reverse", "oracle"), (N, N, N))

    def test_tie_does_not_consult_a_label(self):
        out = measure(*fixture(self.pairs, lambda *_: (False, True, 1, 1)))
        for group in out.values():
            self.assertEqual(group["choices"], [[0, 2, 0, N]])
            for key in ("prefer", "reverse"):
                self.assertEqual(group["scores"][key], group["scores"]["direct"])

    def test_table_specific_choice_and_its_control(self):
        out = measure(*fixture(self.pairs, lambda t, *_: (t > 0, t == 0, int(t == 0), int(t > 0))))
        for group in out.values():
            self.assertEqual(group["scores"]["prefer"]["strict"], N)
            self.assertEqual(group["rotated"]["table"], [[72]*4]*7)
            self.assertEqual(group["rotated"]["key"], [[N]*4]*11)

    def test_key_dependence_flips_complete_groups(self):
        out = measure(*fixture(self.pairs, lambda _, k, op: (k % 2 == 0, k % 2, k % 2, 1-k % 2)))
        for group in out.values():
            self.assertEqual(paired(group, "exact", "direct", "global"), (48, 48, 0))
            self.assertEqual(paired(group, "strict", "direct", "global"), (0, 0, 0))
            self.assertEqual(total(group["paired"], 1, "oracle"), N)
            self.assertEqual(group["rotated"]["key"][0], [0]*4)
            self.assertEqual(group["rotated"]["key"][1], [N]*4)

    def test_both_wrong_and_both_correct(self):
        for answer in (False, True):
            case = fixture(self.pairs, lambda *_: (answer, answer, 2, 0))
            panel = measure(*case)
            self.assertEqual(verify_panel(json.loads(json.dumps(panel)), *case[-2:]), panel)
            for group in panel.values():
                self.assertEqual(group["choices"], [[1, 3 if answer else 0, 1, N]])
                self.assertEqual(total(group["paired"], 1, "oracle"), int(answer)*N)

    def test_no_raw_predictions_and_no_mutation(self):
        rng = Random(901)
        case = fixture(self.pairs, lambda *_: tuple(rng.randrange(3) for _ in range(4)))
        before = deepcopy(case)
        result = measure(*case)
        self.assertEqual(before, case)
        self.assertEqual(set(result), set(NAMES))
        for group in result.values():
            self.assertEqual(set(group), {"n", "paired", "choices", "scores", "rotated"})
            for r in group["scores"].values():
                self.assertEqual(set(r), set(FIELDS))
                self.assertTrue(all(type(v) is int for v in r.values()))

    def test_incomplete_or_repeated_table_bank(self):
        case = fixture(self.pairs, lambda *_: (True, True, 1, 1))
        for bad in (self.pairs[:7], self.pairs[:1]*8):
            with self.assertRaises(ValueError):
                measure(bad, *case[1:])

    def test_reject_changed_anchor_and_caller(self):
        case = fixture(self.pairs, lambda *_: (False, True, 1, 0))
        panel = measure(*case)
        native, assisted = case[-2:]
        wrong = deepcopy(native)
        wrong["BB"]["joint"] -= 1
        with self.assertRaisesRegex(ValueError, "direct comparison"):
            verify_panel(panel, wrong, assisted)
        wrong = deepcopy(assisted)
        wrong["to_ab"]["paired"]["exact"]["gained"] = 0
        with self.assertRaisesRegex(ValueError, "caller intersection"):
            verify_panel(panel, native, wrong)

    def test_reject_damaged_aggregate(self):
        case = fixture(self.pairs, lambda *_: (True, True, 1, 0))
        result = measure(*case)
        mutations = (
            lambda g: g.update(n=True),
            lambda g: g["scores"]["prefer"].update(stop=0),
            lambda g: g["paired"][0].__setitem__(0, False),
            lambda g: g["paired"][0].__setitem__(1, 0),
            lambda g: g["choices"][0].__setitem__(1, 2),
            lambda g: g["choices"].append(g["choices"][0]),
            lambda g: g["rotated"]["table"].pop(),
            lambda g: g["rotated"]["key"][0].__setitem__(3, 0),
            lambda g: g.update(raw=[]),
        )
        for fn in mutations:
            out = deepcopy(result)
            fn(out["AB"])
            with self.assertRaises(ValueError):
                verify_panel(out, *case[-2:])
