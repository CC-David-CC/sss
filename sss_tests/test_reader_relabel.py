"""Control the answer, handoff, stop and displayed relation names independently."""

from copy import deepcopy
from itertools import product
import json
from random import Random
import unittest

from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, Request, views
from sss.suites.ascii_school.reader_substeps import panels, topology
from sss.suites.ascii_school.structured_teaching import STOP
from tools.residual.reader_relabel import (
    EDITS, NAMES, POLICIES, choose, exchange, measure, mirror, other, reconcile, requests, sizes,
)


def fake(calls, trip=None):
    """A reader that follows both tags unless a particular written program always fails."""
    reply, routes = [], []
    for req in calls:
        if req.ops == trip:
            reply.append((0, STOP))
        else:
            reply.append((req.answer(), STOP))
        routes.append(req.trace())
    return [reply, routes, routes]


class Relabel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panels()
        cls.pairs = cls.data["fresh"][:2]
        cls.bank = requests(cls.pairs)
        cls.alt = [Request(exchange(q.table), q.key, other(q.ops)) for q in cls.bank]

    def test_input_changes_exactly_tags_and_instructions(self):
        for a, b in zip(self.bank, self.alt, strict=True):
            x, op = a.inputs()
            y, alt = b.inputs()
            self.assertEqual(op ^ 1, alt)
            self.assertEqual([i for i in range(99) if x[i] != y[i]], [1, *range(3, 98, 4)])
            self.assertTrue(all({u, v} == {12, 13} for u, v in zip(x, y) if u != v))
            self.assertEqual((a.answer(), a.trace()), (b.answer(), b.trace()))

    def test_control_identity_on_both_panels(self):
        for p, ab, aa in (("fresh", 508, 535), ("validation", 525, 521)):
            d = sizes(self.data[p])
            for name in NAMES:
                n = ab if name in ("AB", "BA") else aa
                self.assertEqual(d[name], dict(different=n, equal=576-n))
            for rows, _ in self.data[p]:
                for key, ops in product(KEYS, PROGRAMS):
                    x = Request(rows, key, ops)
                    a = Request(rows, key, other(ops))
                    b = Request(exchange(rows), key, ops)
                    self.assertEqual((a.answer(), a.trace()), (b.answer(), b.trace()))
                    self.assertTrue(all(i != j for i, j in zip(a.trace(), x.trace())))

    def test_no_development_topology_reused(self):
        seen = {topology(t) for r, _ in self.data["practice"] for t in (r, exchange(r))}
        for p in ("validation", "fresh"):
            for r, _ in self.data[p]:
                for t in (r, exchange(r)):
                    key = topology(t)
                    self.assertNotIn(key, seen)
                    seen.add(key)

    def test_solver_and_six_views(self):
        out = measure(self.pairs, fake(self.bank), fake(self.alt))
        for name in NAMES:
            for policy in POLICIES:
                self.assertEqual(set(out["scores"][name][policy].values()), {24})
            for r in out["controls"][name].values():
                self.assertEqual(r["all_four"], r["n"])
        self.assertEqual(reconcile(json.loads(json.dumps(out)), sizes(self.pairs)), out)

    def test_only_the_displayed_ba_breaks(self):
        out = measure(self.pairs, fake(self.bank, (1, 0)), fake(self.alt, (1, 0)))
        for name, rows in out["scores"].items():
            self.assertEqual(rows["direct"]["exact"], 0 if name == "BA" else 24)
            self.assertEqual(rows["direct"]["strict"], 24 if name == "AB" else 0)
            self.assertEqual(rows["global"]["strict"], 24 if name == "BA" else 0)
            self.assertEqual(rows["to_ab"]["strict"], 24)
            self.assertEqual(rows["to_ba"]["strict"], 0)
        r = out["controls"]["BA"]["different"]
        self.assertEqual(r["n"], r["gain"])
        self.assertEqual(r["gain_with_controls"], 0)
        self.assertEqual(r["gain_with_rows"], r["gain"])

    def test_dropping_the_stop_changes_whole_answers(self):
        x = fake(self.bank)
        x[0] = [(v, 0) for v, _ in x[0]]
        out = measure(self.pairs, x, fake(self.alt))
        for name in NAMES:
            r = out["scores"][name]["direct"]
            self.assertEqual((r["symbol"], r["stop"], r["exact"], r["strict"]), (24, 0, 0, 0))

    def test_views_are_decided_independently(self):
        pair = self.pairs[0]
        for ops in PROGRAMS:
            group = views(pair, 2, ops)
            self.assertEqual(tuple(group), EDITS)
            for policy in POLICIES:
                for req in group.values():
                    a, b = req.ops
                    expected = {"direct": False, "global": True, "to_ab": a > b, "to_ba": a < b}
                    self.assertEqual(choose(policy, req.ops), expected[policy])

    def test_independent_random_response_counts(self):
        rng = Random(31)
        def outputs(bank):
            return [[(rng.randrange(n), rng.randrange(n)) if rng.randrange(3) == 1 else y for y in seq]
                    for seq, n in zip(fake(bank), (32, 24, 24))]
        left, right = outputs(self.bank), outputs(self.alt)
        actual = measure(self.pairs, left, right)
        answers = dict(zip(self.bank+self.alt, left[0]+right[0], strict=True))
        for policy in POLICIES:
            for name, ops in zip(NAMES, PROGRAMS):
                n = 0
                for pair, k in product(self.pairs, KEYS):
                    wins = []
                    for req in views(pair, k, ops).values():
                        a, b = req.ops
                        swap = policy == "global" or policy == "to_ab" and a > b or policy == "to_ba" and a < b
                        new = Request(exchange(req.table), req.key, other(req.ops)) if swap else req
                        wins.append(answers[new] == (req.answer(), STOP))
                    n += all(wins)
                self.assertEqual(actual["scores"][name][policy]["strict"], n)

    def test_malformed_predictions_or_table_rejected(self):
        for column, value in ((0, 32), (0, True), (1, -1), (2, 24), (2, .5)):
            bad = fake(self.bank)
            bad[column][0] = (value, 1)
            with self.assertRaises(ValueError):
                measure(self.pairs, bad, fake(self.alt))
        with self.assertRaises(ValueError):
            measure(self.pairs, fake(self.bank[:-1]), fake(self.alt))
        with self.assertRaises(ValueError):
            exchange([(0, 0, 1, 2)]*24)
        with self.assertRaises(ValueError):
            mirror((self.pairs[0][0], self.pairs[0][0]))
        with self.assertRaises(ValueError):
            measure(self.pairs*2, fake(self.bank*2), fake(self.alt*2))

    def test_reject_changed_counts(self):
        valid = measure(self.pairs, fake(self.bank), fake(self.alt))
        for path in (("scores", "AB", "direct", "exact"), ("scores", "BA", "to_ab", "strict"),
                     ("controls", "AB", "different", "query"), ("controls", "BA", "equal", "rows_old"),
                     ("kept", "BB", "global", "strict"), ("scores", "AA", "global", "second")):
            obj = deepcopy(valid)
            a, b, c, d = path
            obj[a][b][c][d] -= 1
            with self.assertRaises(ValueError):
                reconcile(obj, sizes(self.pairs))

    def test_detect_resorted_programs(self):
        from tools.residual.reader_relabel import check_inputs

        def inputs(bank):
            return list(zip(*(r.inputs() for r in bank), strict=True))

        direct = inputs(self.bank) + fake(self.bank)[:2]
        check_inputs(self.pairs, direct, inputs(self.alt))
        wrong = requests([mirror(p) for p in self.pairs])
        with self.assertRaises(ValueError):
            check_inputs(self.pairs, direct, inputs(wrong))
        with self.assertRaises(ValueError):
            check_inputs(self.pairs, direct, inputs(self.alt[:-1]))
        with self.assertRaises(ValueError):
            check_inputs(self.pairs, inputs(wrong) + fake(self.bank)[:2], inputs(self.alt))

    def test_original_evaluation_checks(self):
        from tools.residual.reader_relabel import check_reference

        def record(n):
            score = dict(exact=n, strict=n, stop=n, native=[n, n], helper=[n, n],
                         edits={k: dict(both=n) for k in EDITS[1:]})
            return dict(stages=[deepcopy(score) for _ in range(4)])

        out = measure(self.pairs, fake(self.bank), fake(self.alt))
        order = {k: dict(n=n, both=n, flips=n if k == "different" else 0)
                 for k, n in sizes(self.pairs)["BA"].items()}
        ref = dict(cells=dict(familiar=record(72), omitted=record(24)), order=order)
        check_reference(out, ref)
        for field in ("native", "helper"):
            bad = deepcopy(ref)
            bad["cells"]["omitted"]["stages"][2][field][1] -= 1
            with self.assertRaises(ValueError):
                check_reference(out, bad)
        ref["order"]["different"]["flips"] -= 1
        with self.assertRaises(ValueError):
            check_reference(out, ref)

    def test_fixed_ab_can_pass_all_originals_but_miss_the_edits(self):
        from tools.residual.reader_relabel_controls import references

        refs = references(self.pairs)["BA"]
        for condition in POLICIES:
            self.assertEqual(refs[condition]["solver"], dict(original=24, strict=24))
        for condition in ("global", "to_ab"):
            self.assertEqual(refs[condition]["fixed"], dict(original=24, strict=0))
        for condition in ("direct", "to_ba"):
            self.assertEqual(refs[condition]["fixed"]["original"], sizes(self.pairs)["BA"]["equal"])
