import unittest

import torch

from .reader_substeps_keys import candidates, diagnostic, evaluate, identity, initialized, panels, prepare, restrict


class KeyAccess(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = prepare({"fresh": panels()["fresh"][:2]}, False)
        cls.net = initialized(7612, True, "cpu", True)[0].eval()

    def test_preserve_operations_and_marginals(self):
        bank = self.panel["fresh"][0]
        masks, wrong = candidates(bank)
        self.assertFalse((masks["correct"] & masks["swapped"]).any())
        self.assertTrue((wrong != bank[2][:, 0]).all())
        for m in masks.values():
            self.assertTrue((m.sum(1) == 2).all())
        self.assertTrue(torch.equal(masks["correct"].view(-1, 12, 24).sum(1),
                                    masks["swapped"].view(-1, 12, 24).sum(1)))

    def test_replay_sham_and_swapped(self):
        net = self.net
        pin = identity(net)
        expected = evaluate(net, self.panel, "cpu", trace_dependency=True)["fresh"]
        panel = self.panel["fresh"]
        out = diagnostic(net, panel, "cpu", expected)
        self.assertEqual(identity(net), pin)
        for name, c in out["cells"].items():
            arms = c["arms"]
            n = {"familiar": 72, "omitted": 24}[name]
            self.assertEqual(arms["native"], arms["sham"])
            self.assertEqual(arms["correct"]["source"], n)
            self.assertEqual(arms["swapped"]["source"], 0)
            for a, b in (("native", "correct"), ("native", "swapped"), ("swapped", "correct")):
                for kind in ("strict", "exact"):
                    delta = c["changes"][a+"_to_"+b][kind]
                    self.assertEqual(delta["kept"]+delta["lost"], arms[a][kind])
                    self.assertEqual(delta["kept"]+delta["gained"], arms[b][kind])
        expected["cells"]["omitted"]["stages"][-1]["stop"] = -1
        with self.assertRaisesRegex(ValueError, "Native output"):
            diagnostic(net, panel, "cpu", expected)

    def test_training_guard_and_cleanup(self):
        mask = torch.ones(1, 24, dtype=torch.bool)
        with self.assertRaisesRegex(ValueError, "Frozen"), restrict(self.net, mask):
            self.fail()
        with torch.inference_mode():
            with self.assertRaisesRegex(ValueError, "deliberate"), restrict(self.net, mask):
                raise ValueError("deliberate")
            self.assertNotIn("packets", vars(self.net.layers[5]))
            net = initialized(7612, True, "cpu", True)[0].train()
            with self.assertRaisesRegex(ValueError, "Frozen"), restrict(net, mask):
                self.fail()
