import unittest

import torch

from .reader_substeps_order import COMMON, INITIAL, identity, initialized, require_rng, rng_pins, start


class InitialStates(unittest.TestCase):
    def test_common_stream_after_initialization(self):
        for mini in (True, False):
            ref, _ = initialized(COMMON, True, "cpu", mini)
            pins = rng_pins("cpu")
            expected = torch.rand(12)
            weights = {identity(ref)}
            del ref
            for seed in (7613, 7614):
                net, opt, record = start((seed, COMMON, 0, 12288), "cpu", mini=mini)
                self.assertEqual(record["initial"], identity(net))
                if not mini:
                    self.assertEqual(record["initial"], INITIAL[seed])
                self.assertEqual(record["rng"], pins)
                self.assertTrue(record["fresh"])
                self.assertFalse(opt.state)
                require_rng("cpu", list(pins))
                self.assertTrue(torch.equal(torch.rand(12), expected))
                with self.assertRaisesRegex(ValueError, "random state"):
                    require_rng("cpu", pins)
                weights.add(record["initial"])
                del net, opt
            self.assertEqual(len(weights), 3)

    def test_historical_starts_and_rollbacks(self):
        for seed in INITIAL:
            initialized(seed, True, "cpu", True)
            pins = rng_pins("cpu")
            for phase in (1, 2):
                _, _, info = start((seed, seed, phase, 36864), "cpu", mini=True)
                self.assertEqual(info["rng"], pins)
                self.assertFalse(info["fresh"])
            with self.assertRaisesRegex(ValueError, "registered"):
                start((seed, seed, 0, 49152), "cpu", mini=True)
