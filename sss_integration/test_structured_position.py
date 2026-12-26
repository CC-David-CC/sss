from random import Random
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import Example, panels
from .structured_rebinding import POSITION, placement, transform
from .structured_teaching import batch


class Position(unittest.TestCase):
    def test_only_the_requested_positions_move(self):
        examples = [g["original"] for g in panels(48, 24)["practice"]]
        bank = batch(examples, "cpu")
        state = torch.get_rng_state()
        for epoch in (0, 97, 511):
            for arm in POSITION:
                rng = Random(f"rebinding-1/order/{0 if arm == 'fixed' else epoch}")
                expected = []
                equal = 0
                for e in examples:
                    perm = rng.sample(range(24), 24)
                    p = e.support()
                    if arm in ("move", "distractors"):
                        perm.remove(p)
                        a, b = perm[:2]
                        partner = p if arm == "move" else b
                        perm = list(range(24))
                        perm[partner], perm[a] = perm[a], perm[partner]
                    elif arm == "stationary":
                        j = perm.index(p)
                        perm[j], perm[p] = perm[p], perm[j]
                    equal += sum(i != v and v != p and e.rows[v][3] == e.value for i, v in enumerate(perm))
                    expected.append(Example(e.query, tuple(e.rows[v] for v in perm), e.value))
                got, stats = transform(bank, arm, epoch)
                for x, y in zip(got, batch(expected, "cpu"), strict=True):
                    self.assertTrue(torch.equal(x, y))
                self.assertEqual(stats["partner_answer"], equal)
                self.assertEqual(stats["answer"], 48)
                for j in range(24):
                    self.assertEqual(stats[f"placed_{j}"], sum(e.support() == j for e in expected))
                if arm in ("move", "distractors"):
                    self.assertEqual(stats["rows"], 48*22)
                if arm != "fixed":
                    self.assertEqual(stats["support"], 0 if arm == "move" else 48)
        self.assertTrue(torch.equal(torch.get_rng_state(), state))
        self.assertTrue(all(torch.equal(x, y) for x, y in zip(bank, batch(examples, "cpu"), strict=True)))
        with self.assertRaises(ValueError):
            placement(torch.arange(24)[None], torch.tensor([0]), "order")

    def test_position_arms_restart(self):
        from .dnpa_probe import identity
        from .structured_delayed import optimizer
        from .structured_rebinding import BASE, epoch_batches
        from .structured_smoke import restart, train
        from .structured_teaching import Learner

        bank = batch([g["original"] for g in panels(24, 24)["practice"]], "cpu")
        ids = [0]*(BASE*8)+list(range(24))*32
        for taught in (False, True):
            torch.manual_seed(7310)
            net = Learner(True, 32, 64, 4, 4)
            net.taught = taught
            opt = optimizer(net)
            train(net, opt, tuple(x[:8] for x in bank))
            start = identity(net)
            after = {}
            for arm in (*POSITION, "order"):
                batches, _ = epoch_batches(bank, ids, BASE, arm, "cpu")
                after[arm] = restart(net, opt, batches[:2], "cpu")["model"]
                self.assertEqual(identity(net), start)
            self.assertEqual(after["fixed"], after["order"])
            self.assertEqual(len(set(after.values())), 4)
