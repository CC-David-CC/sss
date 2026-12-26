"""Software fixture only. No trained checkpoint, optimizer or external data."""

import unittest

import torch

from sss.suites.ascii_school.structured_teaching import MASK
from .dnpa_probe import identity
from .reader_compose import Composer


class KeySlot(unittest.TestCase):
    @torch.inference_mode()
    def test_header_only_and_no_change_to_native(self):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(7612)
            for packet in (True, False):
                net = Composer(packet, 32, 64, 4, 8).eval()
                before = identity(net)
                k = torch.arange(32) % 12
                x = torch.randint(0, 26, (32, 99))
                x[:, 0] = k
                instruction = 12+k % 2
                dummy = torch.full_like(x, MASK)
                dummy[:, 0] = k
                for previous in (None, torch.randint(14, 26, (32,))):
                    suffix = None if previous is None else torch.full_like(previous, MASK)
                    table = net(dummy, torch.full_like(k, MASK), suffix)[1][3][:12, 0]
                    native = net(x, instruction, previous)
                    original = native[1][3]
                    self.assertTrue(torch.equal(original[:, 0], table[k]))
                    for codes in (k, (k+1) % 12):
                        calls = []

                        def replace_key(module, args):
                            residual, count, mode, patch = args
                            self.assertIsNone(patch)
                            self.assertTrue(torch.equal(residual, original))
                            changed = residual.clone()
                            changed[:, 0] = table[codes]
                            calls.append(changed)
                            return changed, count, mode, patch

                        handle = net.layers[4].register_forward_pre_hook(replace_key)
                        try:
                            result = net(x, instruction, previous)
                        finally:
                            handle.remove()
                        self.assertEqual(len(calls), 1)
                        self.assertTrue(torch.equal(calls[0][:, 1:], original[:, 1:]))
                        self.assertTrue(torch.equal(result[1][3], original))
                        if torch.equal(k, codes):
                            for a, b in zip(result, native, strict=True):
                                self.assertTrue(all(torch.equal(u, v) for u, v in zip(a, b, strict=True)))
                        else:
                            self.assertTrue((calls[0][:, 0] != original[:, 0]).any(1).all())
                        replay = net(x, instruction, previous)
                        self.assertTrue(torch.equal(replay[-1][0], native[-1][0]))
                self.assertEqual(identity(net), before)
