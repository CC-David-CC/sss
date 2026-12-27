"""Small synthetic policies with independently known decisions."""

from copy import deepcopy
from itertools import product
import unittest

import torch

from ..dnpa_probe import identity
from .controller import Policy
from .position import KEYS, MODES, _passes, inspect_policy


def positional():
    # Each symbol votes for its own relation. Each logical position
    # votes for its own key source and final flag. Native attention is
    # exactly uniform. Table 0 is the only table for the binary task.
    model = Policy().eval()
    with torch.no_grad():
        for p in model.parameters():
            p.zero_()
        model.symbol.weight[0, 0] = model.symbol.weight[1, 1] = 1
        model.head.bias[0] = 1
        for j in range(2):
            model.head.weight[2+j, 64+j] = 1
            for i in (4, 6):
                model.head.weight[i+j, 64+24+j] = 1
    return model


class Position(unittest.TestCase):
    def test_known_controls(self):
        model = positional()
        original = identity(model)
        x = inspect_policy(model)
        self.assertEqual(x["model"], original)
        self.assertEqual(identity(model), original)
        self.assertEqual(set(x["modes"]), set(MODES))
        for name in ("AA", "AB", "BA", "BB"):
            rows = {k: v["orders"][name] for k, v in x["modes"].items()}
            self.assertEqual(rows["both"]["relations"], {name: KEYS})
            self.assertEqual(rows["both"]["margin"], [1., 1.])
            self.assertEqual(rows["both"]["slot_mass"], [1., 1.])
            self.assertEqual(rows["both"]["fields"], [[KEYS]*4]*2)
            self.assertEqual(rows["both"]["both"], KEYS)
            self.assertEqual(rows["both"]["gained"], KEYS)
            self.assertEqual(rows["both"]["lost"], 0)
            self.assertEqual(rows["reverse"]["relations"], {name[::-1]: KEYS})
            self.assertEqual(rows["reverse"]["hypothetical"], KEYS)
            self.assertEqual(rows["reverse"]["both"], 0)
            self.assertEqual(rows["reverse"]["slot_mass"], [0., 0.])
            self.assertEqual(rows["native"], rows["equal"])
            self.assertEqual(rows["equal"]["slot_mass"], [.5, .5])
            self.assertEqual(rows["first"]["slot_mass"], [1., .5])
            self.assertEqual(rows["second"]["slot_mass"], [.5, 1.])
            self.assertEqual(rows["native"]["both"], 0)
        for j in (0, 1):
            self.assertEqual(x["modes"]["both"]["edits"][j],
                             dict(pairs=24, changed=24, correct=24))
            self.assertEqual(x["modes"]["reverse"]["edits"][j],
                             dict(pairs=24, changed=0, correct=0))

    def test_tie_is_visible(self):
        x = inspect_policy(positional())["modes"]["native"]["orders"]
        self.assertEqual(x["BA"]["relations"], {"AA": KEYS})
        self.assertEqual(x["BA"]["ties"], [[0, KEYS, KEYS, KEYS]]*2)
        self.assertEqual(x["BA"]["margin"], [0., 0.])
        self.assertEqual(x["BA"]["both_relations"], 0)

    def test_eligibility(self):
        for i in (0, 2, 3):
            p = positional()
            with torch.no_grad():
                p.head.bias[i*2+1] = 4
            data = inspect_policy(p)["modes"]["both"]["orders"]["BA"]
            self.assertEqual(data["eligible"], 0)
            self.assertEqual(data["both_relations"], KEYS)
            self.assertEqual(data["both"], 0)

    def test_nontrivial_match(self):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(615)
            p = Policy().eval()
            ops = torch.tensor(list(product((0, 1), repeat=2)))
            keys = torch.arange(4)
            field, _ = _passes(p, ops, keys, "native")
            out, h = p(p.memory(ops), keys, torch.zeros(4), torch.zeros(4, 64))
            final, _ = p(p.memory(ops), keys, torch.ones(4), h)
            torch.testing.assert_close(field[:, 0], out, atol=0, rtol=0)
            torch.testing.assert_close(field[:, 1], final, atol=0, rtol=0)
            # The second-only edit cannot affect the first output. The
            # first-only edit can change a learned second decision.
            early, _ = _passes(p, ops, keys, "first")
            late, _ = _passes(p, ops, keys, "second")
            torch.testing.assert_close(field[:, 0], late[:, 0], atol=0, rtol=0)
            self.assertFalse(torch.equal(field[:, 1], early[:, 1]))
            a = inspect_policy(p)
            self.assertEqual(a, inspect_policy(deepcopy(p)))
            self.assertTrue(all(t.grad is None for t in p.parameters()))
            for data in a["modes"].values():
                for order, row in data["orders"].items():
                    ref = a["modes"]["native"]["orders"][order]
                    self.assertEqual(row["kept"]+row["gained"], row["both"])
                    self.assertEqual(row["kept"]+row["lost"], ref["both"])
                    self.assertEqual(row["hypothetical"]+row["eligible"], KEYS)
                    self.assertLessEqual(row["both"], row["eligible"])

    def test_rejects_drift(self):
        with self.assertRaises(ValueError):
            inspect_policy(Policy())
        with self.assertRaises(ValueError):
            inspect_policy(Policy().double().eval())
        p = positional()
        p.positions[0, 0] = 0
        with self.assertRaises(ValueError):
            inspect_policy(p)
        p = positional()
        with torch.no_grad():
            p.head.bias[0] = float("nan")
        with self.assertRaises(ValueError):
            inspect_policy(p)


if __name__ == "__main__":
    unittest.main()
