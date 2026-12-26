import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .reader_compensation import crossed, replay
from .reader_recovery import adapt, batch, identity, prepare
from .structured_teaching import Learner


class CompensationReplay(unittest.TestCase):
    def test_reproduces_history_and_checks_probes(self):
        data = panels(48, 24)
        examples = [g["original"] for g in data["practice"]]
        bank = [batch(examples[j:j+8], "cpu") for j in range(0, 48, 8)]
        old, new = (prepare(data["validation"][j:j+8]) for j in (0, 8))
        torch.manual_seed(7630)
        net = Learner(True, 32, 64, 4, 8).eval()
        initial = identity(net)
        for name in ("sham", "four"):
            ref = adapt(net, bank, {"fresh": old}, name, (0, 2, 6))
            ref["model"] = initial
            for r in [*ref["rows"], ref["restored"]]:
                del r["panels"]["fresh"]["private"]
            final = replay(net, bank, name, ref)
            result = crossed(final, bank, old, new, name, ref)
            self.assertEqual(set(result), {"sham", "four", "six", "both"})
            self.assertFalse(any(m.out._forward_hooks for m in final.layers))
            self.assertEqual(identity(net), initial)
            ref["restored"]["fit"] += 1
            with self.assertRaisesRegex(ValueError, "prior behavior"):
                crossed(final, bank, old, new, name, ref)
            ref["rows"][1]["model"] = initial
            with self.assertRaisesRegex(ValueError, "diverged"):
                replay(net, bank, name, ref)
