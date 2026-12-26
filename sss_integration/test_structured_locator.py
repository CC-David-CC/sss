import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_locator import diagnostic, difference, extract, selectors
from .structured_teaching import batch, Learner
from .structured_probe import observe


class Locator(unittest.TestCase):
    def test_direct_lookup_can_hide_a_wrong_address(self):
        groups = panels(24, 24)["validation"]
        tokens, truth, support, _ = batch([g["original"] for g in groups], "cpu")
        self.assertTrue(torch.equal(extract(tokens, support), truth))
        other = torch.tensor([next(i for i, row in enumerate(g["original"].rows)
                                   if i != index and row[3] == g["original"].value)
                              for g, index in zip(groups, support.tolist(), strict=True)])
        self.assertFalse((other == support).any())
        self.assertTrue(torch.equal(extract(tokens, other), truth))
        q = selectors(other, support, support, 24)
        self.assertFalse((q["wrong"] == support).any())
        self.assertTrue(torch.equal(q["permuted"], other.roll(1)))
        self.assertEqual(difference(other == support, support == support), dict(delta=-24, low=-24, high=-24))

    def test_replay_and_patches(self):
        groups = panels(24, 24)["validation"][:8]
        data = {k: batch([g[k] for g in groups], "cpu") for k in groups[0]}
        for packet in (False, True):
            torch.manual_seed(7310)
            net = Learner(packet, 32, 64, 4, 4)
            ref = dict(observe(net, groups, "cpu"), step=768, model=identity(net))
            actual = diagnostic(net, data, ref, True)
            self.assertEqual(identity(net), ref["model"])
            self.assertEqual(actual["stages"][-1]["locations"]["oracle"]["direct"]["groups"], 8)
            self.assertEqual(actual["patches"]["wrong"]["scores"]["exact"], ref["patches"]["wrong"]["exact"])
            ref["correct"][0] ^= 1
            with self.assertRaisesRegex(ValueError, "unpatched"):
                diagnostic(net, data, ref, False)
