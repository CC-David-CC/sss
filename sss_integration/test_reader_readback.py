import unittest
import torch

from sss.suites.ascii_school.reader_ports import panels
from .dnpa_probe import identity
from .reader_ports import evaluate
from .reader_readback import bins, compare, decisions, measure
from .structured_teaching import Learner


class Readback(unittest.TestCase):
    def test_choices(self):
        weights = torch.tensor([[.1, .1], [.03, .12]])
        scores = torch.tensor([[0., 2.], [1., 0.]])
        got = decisions(weights, scores)
        self.assertEqual(got["hard"].tolist(), [[1, 0], [0, 1]])
        self.assertTrue(torch.equal(got["helper"], got["reverse"]))
        self.assertTrue(torch.equal(got["hard"], got["helper_reverse"]))
        torch.testing.assert_close(got["soft"], torch.tensor([[.5, .5], [.2, .8]]))
        for patch in got.values():
            torch.testing.assert_close(patch.sum(1), torch.ones(2))
        with self.assertRaises(ValueError):
            decisions(torch.zeros_like(weights), scores)

    def test_indexed_before_permutation(self):
        for seed in (7511, 7512, 7513):
            data = panels(seed, "validation")["extra"]
            a = [1]+[0]*47
            b = [0]*8+[1]*8+[0]*32
            self.assertEqual(bins(data, a, b), [-1, 8, 0])
            self.assertEqual(compare(a, b), dict(lost=1, gained=8, retained=0))
            with self.assertRaises(ValueError):
                bins(data[:-1], a[:-1], b[:-1])

    def test_match_original_in_both_formats(self):
        groups = panels(7511, "validation")["extra"]
        for packet in (False, True):
            torch.manual_seed(76)
            net = Learner(packet, 32, 64, 4, 8)
            with self.assertRaisesRegex(ValueError, "frozen"):
                measure(net, groups)
            pin = identity(net)
            old = evaluate(net, groups, "cpu")
            net.requires_grad_(False)
            new = measure(net, groups)
            self.assertEqual(pin, identity(net))
            for name in ("wrong", "oracle"):
                self.assertEqual(new["reads"][name]["score"], old["patches"][name])
            for key in ("exact", "strict", "stop", "common"):
                self.assertEqual(new["free"][key], old["stages"][-1][key])
            self.assertEqual(new["direct"]["hard"], old["direct"]["native"])
            self.assertEqual(new["direct"]["helper"], old["direct"]["helper"])
            self.assertEqual(sum(new["delta"]), new["reads"]["hard"]["score"]["strict"]-new["free"]["strict"])
