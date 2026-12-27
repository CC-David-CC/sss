"""The independent table solver is used by these fixtures only."""

import unittest

from sss.suites.ascii_school.reader_context_choice import (
    Decision, MASK, MODES, Observation, PAYLOAD, STOP, choose, counts,
    grade, observations, transition, visible,
)
from sss.suites.ascii_school.reader_context_cues import bank


def solve(x):
    return next(x[j+3] for j in range(2, 98, 4) if x[j:j+2] == x[:2])


def emit(xs):
    return [(solve(x), STOP) for x in xs]


def score(xs, ys):
    return [-.1 if solve(x) == y else -8. for x, y in zip(xs, ys, strict=True)]


class Choice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panels = bank()

    def test_only_displayed_examples_decide(self):
        for cases in self.panels.values():
            for mode in MODES:
                data = observations(cases, mode)
                self.assertEqual(len(data), 144)
                for obs in data:
                    self.assertEqual(obs.query[1], MASK)
                    for q, a in obs.examples:
                        self.assertEqual(q[1], MASK)
                        self.assertNotEqual(q[0], obs.query[0])
                        self.assertEqual(a is None, mode == "missing")
                results = choose(data, score, emit)
                row, kept = grade(cases, results)
                if mode in ("0", "missing"):
                    self.assertEqual(row["ties"], 144)
                    self.assertFalse(any(kept))
                    self.assertEqual(row["answer"]["u"]+row["answer"]["v"], 48)
                    self.assertEqual(row["answer"]["uv"], 0)
                elif mode != "rotate":
                    self.assertTrue(all(kept))
                    self.assertEqual(row["both"], 48)
                    self.assertEqual(row["rule"]["vw"], 48)
                    self.assertTrue(all(v > 0 for v in row["margin"].values()))
            clean = choose(observations(cases, "7"), score, emit)
            self.assertEqual(clean, choose(observations(cases, "reverse"), score, emit))
            for valid, bad in zip(observations(cases, "7"), observations(cases, "rotate"), strict=True):
                self.assertEqual(valid.query, bad.query)
                self.assertEqual(sorted(valid.examples[j][1] for j in range(7)),
                                 sorted(bad.examples[j][1] for j in range(7)))
                for (q, a), (r, b) in zip(valid.examples, bad.examples, strict=True):
                    self.assertEqual(q, r)
                    self.assertNotEqual(a, b)

    def test_log_evidence_can_overturn_or_spoil_a_decision(self):
        # The signs disagree with the importance-weighted total at the last step.
        ctx = observations(self.panels["same"][:1], "3")[0]
        odds = [-4., -1., -1., -5., -4., -2.]

        def scores(xs, ys):
            self.assertEqual([x[1] for x in xs], [12, 13]*(len(xs)//2))
            self.assertEqual(ys[::2], ys[1::2])
            return odds[:len(xs)]

        decisions = [choose([Observation(ctx.query, ctx.examples[:n])], scores, emit)[0]
                     for n in range(4)]
        self.assertEqual([d.b_minus_a for d in decisions], [0., 3., -1., 1.])
        self.assertEqual([d.rule for d in decisions], [0, 1, 0, 1])
        self.assertEqual(transition([True, False, False, True], [False, False, True, True]),
                         dict(kept=1, gained=1, lost=1, neither=1))

    def test_distinguish_rule_and_answer(self):
        case = self.panels["same"][:1]
        right = choose(observations(case, "1"), score, emit)
        missing_stop = [Decision(p.rule, p.b_minus_a, (p.output[0], MASK)) for p in right]
        row, _ = grade(case, missing_stop)
        self.assertEqual((row["rule"]["uvw"], row["answer"]["uvw"], row["both"]), (1, 0, 0))
        wrong = [Decision(1-p.rule, -p.b_minus_a, p.output) for p in right]
        row, _ = grade(case, wrong)
        self.assertEqual((row["rule"]["uvw"], row["answer"]["uvw"], row["both"]), (0, 1, 0))
        self.assertEqual(counts([(False, True, True), (True, True, False)])["vw"], 1)

    def test_reject_bad_evidence(self):
        ctx = observations(self.panels["same"][:1], "1")
        with self.assertRaises(ValueError):
            visible(visible(ctx[0].query, 1), 0)
        for scores in ([], [0.]*5, [-1.]*5+[float("nan")], [-1.]*5+[1.]):
            with self.assertRaises(ValueError):
                choose(ctx, lambda x, y: scores, emit)
        with self.assertRaises(ValueError):
            choose(ctx, score, lambda x: [(PAYLOAD, STOP)])
        with self.assertRaises(ValueError):
            observations([], "eight")
