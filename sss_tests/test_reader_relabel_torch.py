"""Compare independent native evaluation on practice tables with no trained reader."""

import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.reader_substeps import panels
from sss_integration.reader_compose_eval import evaluate, prepare
from sss_integration.reader_relabel import aligned, observe
from sss_integration.reader_substeps import initialized
from tools.residual.reader_relabel import check_reference, mirror


class RelabelTorch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = panels()["practice"][:2]
        cls.prepared = prepare({"practice": cls.pairs}, False)
        cls.bank = cls.prepared["practice"][0]

    def test_same_order(self):
        x, op = self.bank[:2]
        original = x.clone()
        _, (new, second) = aligned(self.pairs, self.bank)
        self.assertTrue(torch.equal(x, original))
        self.assertTrue(torch.equal(second, op ^ 1))
        self.assertTrue(torch.equal((x != new).sum(1), torch.full((192,), 25)))
        with self.assertRaises(ValueError):
            aligned(self.pairs[::-1], self.bank)

    @torch.inference_mode()
    def test_frozen_reference(self):
        net, _ = initialized(7612, True, "cpu", True)
        with self.assertRaises(ValueError):
            observe(net, self.pairs, self.bank, "cpu")
        net.eval()
        rng = torch.get_rng_state()
        with patch.object(net, "forward", wraps=net.forward) as forward:
            actual = observe(net, self.pairs, self.bank, "cpu")
            self.assertEqual(forward.call_count, 24)
        ref = evaluate(net, self.prepared, "cpu")["practice"]
        check_reference(actual, ref)
        transformed = prepare({"practice": tuple(map(mirror, self.pairs))}, False)
        flipped = evaluate(net, transformed, "cpu")["practice"]
        direct = actual["scores"]
        for field in ("exact", "strict", "stop"):
            self.assertEqual(direct["AB"]["global"][field],
                             flipped["cells"]["omitted"]["stages"][-1][field])
            self.assertEqual(sum(direct[k]["global"][field] for k in ("BB", "BA", "AA")),
                             flipped["cells"]["familiar"]["stages"][-1][field])
        self.assertTrue(torch.equal(rng, torch.get_rng_state()))
        self.assertTrue(all(p.grad is None for p in net.parameters()))
