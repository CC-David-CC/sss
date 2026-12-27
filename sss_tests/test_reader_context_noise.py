"""Exact corruption weights, paired transitions and leakage checks without a GPU."""

import copy
import unittest
from dataclasses import replace
from math import comb

from sss.suites.ascii_school.reader_context_choice import (
    choose, grade, observations, transition,
)
from sss.suites.ascii_school.reader_context_cues import bank
from sss.suites.ascii_school.reader_context_noise import (
    CONDITIONS, MASS, MAX_N, METHODS, cache, masks, panel, select, symbols, tally, verify_clean,
)
from sss_tests.test_reader_context_choice import emit, score


class Oracle:
    score = staticmethod(score)
    emit = staticmethod(emit)


class NoisyExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.banks = bank()
        cls.cases = cls.banks["other"][:2]
        cls.items = cache(cls.cases, Oracle())
        cls.reference = {}
        past = []
        for n in range(8):
            inputs = observations(cls.cases, str(n))
            row, hits = grade(cls.cases, choose(inputs, score, emit))
            if n:
                row["previous"] = transition(past[-1], hits)
            if n > 1:
                row["one"] = transition(past[1], hits)
            past.append(hits)
            cls.reference[str(n)] = row

    def test_weights_and_prefix_marginals(self):
        self.assertEqual(MAX_N, 7)
        for policy in CONDITIONS:
            distribution = list(masks(policy))
            self.assertEqual(sum(w for _, w in distribution), 78125)
            self.assertTrue(all(type(w) is int and w > 0 for _, w in distribution))
        for n in range(8):
            for prefix in range(1 << n):
                mass = sum(w for m, w in masks("independent") if m % (1 << n) == prefix)
                self.assertEqual(mass, 4**(n-prefix.bit_count()) * 5**(7-n))
        with self.assertRaises(ValueError):
            list(masks("maybe"))

    def test_all_alternative_symbols_screened(self):
        for cases in self.banks.values():
            samples = list(symbols(cases))
            self.assertEqual(len(samples), 48*3*7)
            for i, case in enumerate(cases):
                goals = {q.answer() for q in case.goals}
                for u, v in samples[21*i:21*(i+1)]:
                    self.assertTrue(u != v and not {u, v}.intersection(goals))
            first = cases[0]
            demo = ((first.goals[0], *first.demos[0][1:]), *first.demos[1:])
            with self.assertRaises(ValueError):
                list(symbols([replace(first, demos=demo)]))

    def test_strict_triples_use_shared_position_noise(self):
        results = panel(self.cases, Oracle(), self.reference)
        for method in METHODS:
            for n in range(8):
                # Ties go to A, which cannot solve all U,V,W requests.
                prob = sum(comb(n, c)*4**c for c in range(n//2+1, n+1))*5**(7-n)
                for condition, want in (("independent", prob), ("common", 4*MASS//5),
                                        ("repeat", 4*MASS//5), ("clean", MASS)):
                    row = results[condition][method][n]
                    for key in ("exact", "both", "rule"):
                        self.assertEqual(row[key], 2*want if n else 0)
                    if n > 0:
                        one = results[condition][method][1]
                        prev = results[condition][method][n-1]
                        self.assertEqual(row["exact"], prev["exact"]+row["gained"]-row["lost"])
                        self.assertEqual(row["exact"], one["exact"]+row["gain_from_one"]-row["loss_from_one"])
            seq = results["independent"][method]
            self.assertEqual(seq[1]["exact"], 2*62500)
            self.assertEqual(seq[2]["ties"], 6*25000)
            self.assertEqual(seq[3]["gain_from_one"], 2*10000)
            self.assertEqual(seq[3]["loss_from_one"], 2*2500)

    def test_magnitude_and_vote_can_disagree(self):
        self.assertLess(select([2., 2., -5.], "sum"), 0)
        self.assertEqual(select([2., 2., -5., 0.], "vote"), 1)
        self.assertEqual(select([0., 4., -2.], "vote"), 0)
        with self.assertRaises(ValueError):
            select([1.], "unregistered")

    def test_wrong_generated_stop_is_never_repaired_by_a_correct_vote(self):
        damaged = [replace(item, outputs=((0, -1), (0, -1))) for item in self.items]
        row = tally(self.cases, damaged, "clean", "vote")[1]
        self.assertEqual(row["rule"], 2*MASS)
        self.assertEqual(row["exact"], 0)
        self.assertEqual(row["both"], 0)

    def test_wrong_control_or_incomplete_view_refused(self):
        verify_clean(self.cases, self.items, self.reference)
        changed = copy.deepcopy(self.reference)
        changed["3"]["margin"]["u"] += 1e-7
        with self.assertRaises(ValueError):
            verify_clean(self.cases, self.items, changed)
        with self.assertRaises(ValueError):
            verify_clean(self.cases, self.items[:-1], self.reference)
        with self.assertRaises(ValueError):
            tally(self.cases, self.items[:-1], "clean", "sum")

    def test_incomplete_model_outputs_refused(self):
        for bad in ([], [float("nan")]*84, [1.]*84):
            reader = Oracle()
            reader.score = lambda x, y: bad
            with self.assertRaises(ValueError):
                cache(self.cases, reader)
        reader = Oracle()
        reader.emit = lambda x: []
        with self.assertRaises(ValueError):
            cache(self.cases, reader)
