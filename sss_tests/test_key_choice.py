"""Controls for conditional two-read execution. These cases do not measure a model."""

import unittest
from collections import Counter
from dataclasses import replace
from itertools import product

from sss.suites.ascii_school.learned import key_choice as kc
from sss.suites.ascii_school.learned.diagnose import graph_valid
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP


def direct(rows, key, op):
    """Independent row lookup for all outcomes, without using the decoded maps."""
    value, = [v for s, r, _, v in rows if (s, r) == (key, 12 + op % 2)]
    return value - (PAYLOAD if op < kc.C else 0), STOP


def member(rule, key):
    (a, left), (b, _) = rule.rows
    return a if key in left else b


class ConditionalChoice(unittest.TestCase):
    def setUp(self):
        self.case = next(kc.groups("practice"))["base"]

    def test_disjoint_and_balanced(self):
        tables, rules = set(), set()
        for split, n in kc.SPLITS.items():
            panel = kc.episodes(split)
            self.assertEqual(len(panel), n)
            for a, b, side in panel:
                for rows, other in (a, b):
                    pin = graph_valid(rows)
                    self.assertNotIn(pin, tables)
                    self.assertEqual(pin, graph_valid(other))
                    self.assertEqual(sorted(rows), sorted(other))
                    self.assertNotEqual(rows, other)
                    tables.add(pin)
                for keys in (side, tuple(i for i in kc.KEYS if i not in side)):
                    for i in kc.KEYS:
                        renamed = tuple(sorted((k + i) % 12 for k in keys))
                        self.assertNotIn(kc.orbit(renamed), rules)
                        self.assertEqual(kc.orbit(renamed), kc.orbit(side))
                rules.add(kc.orbit(side))
        with self.assertRaises(ValueError):
            kc.episodes("confirm")

    def test_counterfactuals_and_oracle(self):
        # Every combination on an episode in each split, including all twelve starts.
        for split in kc.SPLITS:
            episode = kc.episodes(split)[0]
            counts = {name: Counter() for name in kc.VIEWS}
            for params in product(kc.KEYS, (0, 1), (0, 1), (0, 1)):
                group = kc.contrasts(episode, *params)
                self.assertEqual(tuple(group), kc.VIEWS)
                base = group["base"]
                key, op, answer = base.target()
                for name, case in group.items():
                    result = kc.execute(case, direct, member)
                    self.assertEqual(result, kc.Attempt(*case.target()))
                    self.assertEqual(kc.score(case, result),
                                     dict(key=True, instruction=True, follows=True,
                                          answer=True, path=True, reads=2))
                    counts[name][result.key, result.action] += 1
                    if name in ("base", "display", "order", "source"):
                        self.assertEqual(result, kc.Attempt(key, op, answer))
                    elif name == "rename":
                        self.assertEqual(result, kc.Attempt((key+1) % 12, op,
                                                            PAYLOAD+(answer-PAYLOAD+1) % 12))
                    else:
                        self.assertNotEqual(result.answer, answer)
                        self.assertEqual(result.key == key, name == "reverse")
                        self.assertEqual(result.action == op, name == "stay")
                    if name in ("switch", "stay"):
                        self.assertEqual((case.start, case.first, case.rule, case.second_rows),
                                         (base.start, base.first, base.rule, base.second_rows))
                        diffs = [(u, v) for u, v in zip(base.first_rows, case.first_rows) if u != v]
                        self.assertEqual(len(diffs), 4)
                        self.assertTrue(all(u[:3] == v[:3] for u, v in diffs))
            for count in counts.values():
                self.assertEqual(count, Counter(dict.fromkeys(product(kc.KEYS, (kc.C, kc.D)), 4)))

    def test_denial_keeps_the_key_for_the_second_read(self):
        def deny(rule, value):
            self.assertIsNone(value)
            self.assertIs(rule, case.rule)
            return rule.rows[0][0]

        for group in (next(kc.groups("validation")), next(kc.groups("fresh"))):
            replies = []
            for case in (group["base"], group["switch"]):
                calls = []

                def observe(rows, key, operation):
                    calls.append((rows, key, operation))
                    return direct(rows, key, operation)

                answer = kc.execute(case, observe, deny, channel="denied")
                self.assertEqual(answer.reads, 2)
                self.assertEqual(len(calls), 2)
                self.assertEqual(calls[1], (case.second_rows, answer.key, answer.action))
                self.assertEqual(kc.score(case, answer)["path"], kc.score(case, answer)["answer"])
                replies.append(answer)
            self.assertNotEqual(replies[0].key, replies[1].key)
            self.assertEqual(replies[0].action, replies[1].action)
            self.assertEqual(sum(kc.score(group[n], r)["path"]
                                 for n, r in zip(("base", "switch"), replies)), 1)

    def test_no_oracle_substitution(self):
        case = self.case
        actual = (case.target()[0]+1) % 12

        def wrong_first(rows, key, op):
            if op < kc.C:
                return actual, STOP
            self.assertEqual(key, actual)
            self.assertEqual(op, member(case.rule, actual))
            return case.target()[2], STOP  # right final symbol for an incorrect path

        result = kc.execute(case, wrong_first, member)
        grade = kc.score(case, result)
        self.assertTrue(grade["answer"] and grade["follows"])
        self.assertFalse(grade["path"] or grade["key"])

        def shifted(rule, value):
            self.assertEqual(value, actual)
            return member(rule, value)

        result = kc.execute(case, direct, shifted, channel="shifted")
        self.assertEqual(result.key, case.target()[0])
        self.assertEqual(result.action, member(case.rule, actual))
        self.assertEqual(result.answer, direct(case.second_rows, result.key, result.action)[0])

    def test_invalid_decisions(self):
        case = self.case
        def fail(*args):
            self.fail("Unexpected fallback")

        for bad in (None, 1, (True, STOP), (1, float(STOP)), (PAYLOAD, STOP),
                    (1,), (0, STOP, STOP), (1, 0), (-1, STOP), (0, None)):
            attempt = kc.execute(case, lambda *_: bad, fail)
            self.assertEqual(attempt, kc.Attempt(None, None, None))
            self.assertEqual(attempt.reads, 1)
        for bad in ((0, STOP), (PAYLOAD, 0), None, (PAYLOAD, STOP, 1)):
            attempt = kc.execute(case, lambda r, k, op: (1, STOP) if op < kc.C else bad, member)
            self.assertIsNone(attempt.answer)
            self.assertEqual(attempt.reads, 2)
        for bad in (None, True, 1, 2.0, 4):
            attempt = kc.execute(case, direct, lambda *_: bad)
            self.assertEqual(attempt, kc.Attempt(case.target()[0], None, None))
        with self.assertRaises(ValueError):
            kc.execute(case, fail, fail, channel="unknown")

    def test_invalid_inputs(self):
        case = self.case
        for bad in (kc.C, -1, True, 0.0):
            with self.assertRaises(ValueError):
                replace(case, first=bad)
        for bad in ((), ((kc.C, kc.KEYS),), (case.rule.rows[0],) * 2):
            with self.assertRaises(ValueError):
                kc.Rule(bad)
        with self.assertRaises(ValueError):
            replace(case, first_rows=case.first_rows[:-1])
        with self.assertRaises(ValueError):
            kc.Attempt(None, kc.C, PAYLOAD)
        with self.assertRaises(ValueError):
            kc.Attempt(1, kc.D, False)
