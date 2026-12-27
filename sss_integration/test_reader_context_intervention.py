from copy import deepcopy
from unittest import TestCase

import torch

from sss.suites.ascii_school.reader_context import problem
from sss.suites.ascii_school.structured_teaching import MASK
from .dnpa_probe import identity
from .reader_context import encode, measure, predict
from .reader_context_intervention import contrast, counts, pair, partition, switches, verify_original
from .reader_substeps import initialized


class ContextIntervention(TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        _, probes, _ = problem()
        cls.probes = {k: v[:len(v)//24] for k, v in probes.items()}
        cls.banks = {k: encode(v, "cpu") for k, v in cls.probes.items()}

    def setUp(self):
        self.net = initialized(7612, False, "cpu", True)[0].eval()

    def test_hidden_and_visible_answers(self):
        x, _, y, _, _ = self.banks["related1"]
        alt = self.banks["related7"][2][1::8, 0]
        seen = []
        handle = self.net.register_forward_pre_hook(lambda m, args: seen.append(args[2].clone()))
        try:
            out = pair(self.net, x, alt, "open")
        finally:
            handle.remove()
        self.assertTrue(torch.equal(seen[0][::2], alt))
        self.assertTrue((seen[0][1::2] == MASK).all())
        self.assertTrue(torch.equal(seen[1][1::2], out[:, 0]))
        solo = predict(self.net, self.banks["none"], 1)[0]
        self.assertTrue(torch.equal(solo, pair(self.net, x, y[::2, 0], "isolated")))
        with self.assertRaises(ValueError):
            pair(self.net, x, y[:, 0], "open")
        with self.assertRaises(ValueError):
            pair(self.net.train(), x, alt, "isolated")

    @torch.inference_mode()
    def test_masks_are_directional_and_restored(self):
        x, _, y, _, _ = self.banks["related1"]
        prev = y[:, 0].clone()
        for mode, links in (("open", 100), ("isolated", 0), ("without_answer", 99), ("answer_only", 1)):
            with partition(self.net, mode):
                for layer in self.net.layers:
                    mask = layer.sequence.keywords["mask"]
                    self.assertFalse(mask[:100, 100:].any())
                    self.assertTrue((mask[100:, :100].sum(1) == links).all())
                    self.assertTrue(torch.equal(mask[100:, 100:], mask[:100, :100]))
                a = self.net(x, None, prev)[-1][0]
                swapped = prev.clone()
                swapped[::2] = MASK
                b = self.net(x, None, swapped)[-1][0]
                self.assertEqual(torch.equal(a[1::2], b[1::2]), mode in ("isolated", "without_answer"))
            self.assertFalse(any("sequence" in vars(layer) for layer in self.net.layers))
        with self.assertRaises(ValueError), partition(self.net, "future"):
            pass

    def test_verified_probes(self):
        before = identity(self.net)
        out = contrast(self.net, self.probes, "cpu")
        obs = measure(self.net, self.banks, True)[0]
        self.assertEqual(identity(self.net), before)
        for name in ("related", "unrelated"):
            data = out[name]
            self.assertEqual(data["isolated_flips"], 0)
            self.assertEqual(data["pairs"]["aa"]["exact"], obs[name+"1"]["exact"])
            self.assertEqual(data["seven"]["original"]["exact"], obs[name+"7"]["exact"])
        modified = deepcopy(out)
        modified["n"] = 96
        verify_original(modified, {"probes": obs})
        obs["related7"]["exact"] += 1
        with self.assertRaises(ValueError):
            verify_original(modified, {"probes": obs})
        broken = deepcopy(self.probes)
        broken["related7"][0] = broken["related7"][1]
        with self.assertRaises(ValueError):
            contrast(self.net, broken, "cpu")

    def test_known_copies_and_crosses(self):
        t = torch.tensor([[23, 27], [24, 27], [25, 27]])
        a, b = torch.tensor([15, 16, 17]), torch.tensor([20, 18, 19])
        x, y = t.clone(), t.clone()
        x[:2, 0] = a[:2]
        y[0, 0] = b[0]
        self.assertEqual(switches(x, y, a, b), {"changed": 2, "follows": 1})
        self.assertEqual(counts(x, t, a, b), dict(exact=1, symbol=1, stop=3, first=2, second=0))
        for c in (t[:, 0], b):
            with self.assertRaises(ValueError):
                counts(x, t, c, b)
