from random import Random
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import Example, panels
from .structured_rebinding import ARMS, transform
from .structured_teaching import batch


class Rebinding(unittest.TestCase):
    def test_practice_only(self):
        examples = [g["original"] for g in panels(24, 24)["practice"]]
        bank = batch(examples, "cpu")
        state = torch.get_rng_state()
        for epoch in (0, 23, 511):
            for arm in ARMS:
                rows = Random(f"rebinding-1/order/{epoch}")
                code = Random(f"rebinding-1/value/{epoch}")
                expected = []
                for e in examples:
                    ordered = rows.sample(list(e.rows), 24) if arm in ("order", "joint") else e.rows
                    perm = code.sample(range(14, 26), 12) if arm in ("binding", "joint") else range(14, 26)
                    updated = tuple((s, r, d, perm[v-14]) for s, r, d, v in ordered)
                    expected.append(Example(e.query, updated, perm[e.value-14]))
                actual, counts = transform(bank, arm, epoch)
                for a, b in zip(actual, batch(expected, "cpu"), strict=True):
                    self.assertTrue(torch.equal(a, b))
                self.assertEqual(counts["both"], sum(a.support() == b.support() and a.value == b.value
                                                     for a, b in zip(expected, examples)))
                if arm == "replay":
                    self.assertEqual(counts, dict(rows=576, codes=288, support=24, answer=24, both=24))
        self.assertTrue(torch.equal(torch.get_rng_state(), state))
        self.assertTrue(all(torch.equal(a, b) for a, b in zip(bank, batch(examples, "cpu"))))
        for arm, epoch in (("invalid", 0), ("joint", -1), ("order", 512)):
            with self.assertRaises(ValueError):
                transform(bank, arm, epoch)

    def test_paired_training_restarts(self):
        from .dnpa_probe import identity
        from .structured_delayed import optimizer
        from .structured_rebinding import BASE, epoch_batches, same_reading
        from .structured_smoke import restart, train
        from .structured_teaching import Learner

        examples = [g["original"] for g in panels(24, 24)["practice"]]
        bank = batch(examples, "cpu")
        ids = list(range(23, -1, -1))*32
        for taught in (False, True):
            torch.manual_seed(7310)
            net = Learner(True, 32, 64, 4, 4)
            net.taught = taught
            opt = optimizer(net)
            train(net, opt, batch(examples[:8], "cpu"))
            start = identity(net)
            after = []
            for arm in ARMS:
                epoch, _ = epoch_batches(bank, [0]*(BASE*8)+ids, BASE, arm, "cpu")
                proof = restart(net, opt, epoch[:2], "cpu")
                self.assertEqual(identity(net), start)
                after.append(proof["model"])
            self.assertEqual(len(set(after)), 4)
            direct = [batch([examples[i] for i in ids[j:j+8]], "cpu") for j in (0, 8)]
            self.assertEqual(restart(net, opt, direct, "cpu")["model"], after[0])
        before = dict(fit=24, model=start, correct=[1, 0], elapsed=1)
        actual = dict(before, transformed=24, elapsed=2)
        same_reading(actual, before)
        for change in (dict(transformed=23), dict(model=after[0]), dict(correct=[0, 1])):
            with self.assertRaises(ValueError):
                same_reading(dict(actual, **change), before)
