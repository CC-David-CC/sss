import json
from pathlib import Path
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_averaging import PRACTICE, draws
from sss.suites.ascii_school.reader_averaging_study import (
    METHODS, PARENTS, PARENT_STEP, READINGS, SEEDS, STEPS, WIDTH, learning_rate,
    order, treatment,
)
from sss.suites.ascii_school.reader_compose import OMIT
from sss.suites.ascii_school.reader_substeps import batches

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"


class GroupedAveraging(unittest.TestCase):
    def test_sealed_parent(self):
        self.assertEqual(set(PARENTS), set(SEEDS))
        for seed, (pin, model, size) in PARENTS.items():
            a = json.loads((ROOT/f"fields-{seed}-packet-staged.json").read_text())
            b = json.loads((ROOT/f"compare-{seed}-packet-staged-36864.json").read_text())
            self.assertEqual((b["design"]["parent"], b["design"]["boundary"]), (pin, model))
            self.assertEqual(a["design"]["steps"][-1], PARENT_STEP)
            self.assertEqual(a["design"]["order"], digest(batches(seed, "staged", PARENT_STEP)))
            self.assertGreater(size, 300_000_000)

    def test_grouped_examples(self):
        self.assertEqual(len(SEEDS)*len(METHODS), 6)
        orders = set()
        for seed in SEEDS:
            banks, data = treatment(seed)
            indices = order(seed)
            self.assertEqual(len(indices), WIDTH*STEPS)
            self.assertEqual(data["views"][0], PRACTICE)
            self.assertEqual(digest(indices), data["order"])
            orders.add(data["order"])
            for t in range(0, len(indices), STEPS):
                self.assertEqual(sorted(indices[t:t+STEPS]), list(range(STEPS)))
            self.assertTrue(all((k*WIDTH)%STEPS == 0 for k in READINGS))
            self.assertTrue(all(set(v).issubset(set(u)) for u, v in zip(banks, draws(seed), strict=True)))
            for a, b, c in zip(*banks, strict=True):
                self.assertNotEqual(a.ops, OMIT)
                self.assertEqual(a.ops, b.ops)
                self.assertEqual(a.ops, c.ops)
                self.assertEqual(a.answer(), b.answer())
                self.assertNotEqual(a.answer(), c.answer())
                self.assertEqual(a.trace(), c.trace())
        self.assertEqual(len(orders), 3)
        with self.assertRaises(ValueError):
            order(7615)

    def test_rate(self):
        lrs = [learning_rate(j) for j in range(STEPS)]
        self.assertEqual(lrs[0], .0003)
        self.assertEqual(lrs[-1], .000075)
        self.assertAlmostEqual(sum(lrs)/len(lrs), .0001875)
        for a, b in zip(lrs, lrs[1:]):
            self.assertAlmostEqual(a-b, .000225/(STEPS-1), places=16)
        for i in (-1, True, STEPS, .5):
            with self.assertRaises(ValueError):
                learning_rate(i)
