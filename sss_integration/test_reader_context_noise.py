"""Exercise the real scorer and decoder on random CPU fixtures only."""

import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_context_cues import bank
from sss.suites.ascii_school.reader_context_noise import CLEAN, MASS
from .dnpa_probe import identity
from .reader_context_choice import Read, measure as clean_measure
from .reader_context_noise import measure, receipts, vacant
from .reader_substeps import initialized


class CachedReplay(unittest.TestCase):
    def test_clean_replay_and_frozen_identity(self):
        torch.set_num_threads(1)
        net, _ = initialized(7612, False, "cpu", True)
        before, state = identity(net), torch.get_rng_state().clone()
        cases = {k: v[:2] for k, v in bank().items()}
        # Even with full batches, CPU kernels can round a log probability
        # differently when a query moves within a batch. Keep each pair
        # of candidate instructions together in its own forward and emit
        # one target at a time. The real replay still uses the original
        # 32-row runtime and checks every published margin exactly.
        class PairedRead(Read):
            def score(self, queries, symbols):
                scores = []
                for i in range(0, len(queries), 2):
                    scores.extend(super().score(queries[i:i+2], symbols[i:i+2]))
                return scores

            def emit(self, queries):
                return [super(PairedRead, self).emit([q])[0] for q in queries]

        with patch("sss_integration.reader_context_choice.Read", PairedRead), \
                patch("sss_integration.reader_context_noise.Read", PairedRead):
            expected = clean_measure(net, cases, "cpu")
            result = measure(net, cases, expected["panels"], "cpu")
        self.assertEqual(result["score_queries"], 2*2*3*7*2*2)
        self.assertEqual(result["final_queries"], 2*2*3*2)
        self.assertEqual(before, identity(net))
        self.assertTrue(torch.equal(state, torch.get_rng_state()))
        self.assertTrue(all(p.grad is None for p in net.parameters()))
        for name, test in result["panels"].items():
            for n, row in enumerate(test["clean"]["sum"]):
                ctrl = expected["panels"][name][str(n)]
                self.assertEqual(row["exact"], ctrl["answer"]["uvw"]*MASS)

    def test_published_clean_receipts(self):
        base = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        for seed in CLEAN:
            record, clean = receipts(base, seed)
            self.assertEqual(record["checkpoint"], clean["checkpoint"])

    def test_new_output_and_partial_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inputs, output = root/"input", root/"result.json"
            inputs.mkdir()
            pin = inputs/"restart.pt"
            self.assertFalse(vacant(pin, inputs/"other.json"))
            self.assertTrue(vacant(pin, output))
            part = root/"result.json.partial"
            part.touch()
            self.assertFalse(vacant(pin, output))
            part.unlink()
            output.symlink_to(root/"nonexistent")
            self.assertFalse(vacant(pin, output))
            output.unlink()
            output.touch()
            self.assertFalse(vacant(pin, output))
