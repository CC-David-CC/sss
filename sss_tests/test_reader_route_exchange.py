"""Verify frozen intervention pairing, order and decision criteria without a model."""

from hashlib import sha256
from pathlib import Path
import unittest

from sss.suites.ascii_school.reader_route_exchange import (
    CONDITIONS, NAMES, PLAN, contrasts, donors, rescue, schedule,
)
from sss.suites.ascii_school.reader_substeps import panels


class RouteExchange(unittest.TestCase):
    def test_plan(self):
        root = Path(__file__).resolve().parents[1]
        doc = root/"docs/residual/reader-transfer/SUBSTEPS-ROUTE-EXCHANGE.md"
        self.assertEqual(sha256(doc.read_bytes()).hexdigest(), PLAN)
        self.assertEqual((len(schedule()), len(set(schedule()))), (18, 18))
        self.assertEqual(schedule()[0], (196608, 7612, "original"))
        self.assertEqual(schedule()[9], (245760, 7612, "original"))
        self.assertEqual(schedule()[-1], (245760, 7614, "varying"))
        self.assertEqual(NAMES, ("AA", "AB", "BA", "BB"))
        self.assertEqual(len(set(CONDITIONS)), 15)
        self.assertEqual(len(set(contrasts())), 22)
        for a, b in contrasts():
            self.assertIn(a, CONDITIONS)
            self.assertIn(b, CONDITIONS)
            self.assertEqual(sum(x != y for x, y in zip(a, b)), 1)

    def test_all_edited_inputs(self):
        for name, pairs in panels().items():
            if name == "practice":
                continue
            calls, ids = donors(pairs)
            self.assertEqual((len(calls), len(ids)), (4608, 4608))
            for i, (j, k) in enumerate(ids):
                target, aligned, wrong = calls[i], calls[j], calls[k]
                self.assertEqual(target.inputs()[0], aligned.inputs()[0])
                self.assertEqual(i == j, target.ops[0] == target.ops[1])
                self.assertEqual(aligned.ops, (target.ops[0],)*2)
                self.assertEqual((aligned.table, aligned.ops), (wrong.table, wrong.ops))
                self.assertEqual(wrong.key, (target.key+1) % 12)
                self.assertEqual(target.trace()[0], aligned.trace()[0])
                self.assertNotEqual(aligned.trace()[0], wrong.trace()[0])
                self.assertNotEqual(aligned.answer(), wrong.answer())
                self.assertNotEqual(target.answer(), type(target)(target.table, wrong.key, target.ops).answer())
            with self.assertRaises(ValueError):
                donors([pairs[0], pairs[0]])

    def test_no_rescue_on_a_tie_or_a_tradeoff(self):
        def observed(a, b):
            return dict(exact=a, edits=dict(order=dict(both=b)))
        def outcome(a, b):
            return rescue(dict(target=observed(a, b), baseline=observed(25, 11), negative=observed(20, 19)))
        self.assertTrue(outcome(26, 20))
        self.assertFalse(outcome(25, 20))
        self.assertFalse(outcome(26, 19))
        self.assertFalse(outcome(27, 9))
        with self.assertRaises(ValueError):
            outcome(25, 26)
