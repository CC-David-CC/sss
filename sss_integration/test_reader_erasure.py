import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .reader_budget import locate
from .reader_erasure import ACTIONS, intervene, modify
from .reader_retarget import batch, cases, predicted
from .structured_teaching import Learner


class Erase(unittest.TestCase):
    def test_local_values_and_layer_window(self):
        memory = torch.arange(8*8*24).float().view(8, 8, 24, 1)
        pair = torch.stack((torch.arange(8), torch.arange(8)+1), 1)
        new = torch.full((8, 8, 2, 1), -1.)
        for name in ACTIONS:
            actual = modify(memory, pair, new, name)
            expected = memory.clone()
            for i in range(8):
                expected[i, :, i] = 0 if name == "current" else -1
                if name.startswith("mean"):
                    expected[i, :, i+1] = memory[i, :, [k for k in range(24) if k not in pair[i]]].mean(1)
                elif name.startswith(("dual", "sham")):
                    expected[i, :, i+1] = -1
                elif name.startswith("zero"):
                    expected[i, :, i+1] = 0
                elif name == "early":
                    expected[i, :4, i+1] = 0
                elif name == "late":
                    expected[i, 4:, i+1] = 0
            torch.testing.assert_close(actual, expected)
        with self.assertRaises(ValueError):
            modify(memory, pair[:, :1].expand(-1, 2), new, "zero")

    @torch.inference_mode()
    def test_both_forwards_against_original_rewrites(self):
        torch.manual_seed(7689)
        net = Learner(True, 32, 64, 4, 8).eval()
        x = batch(cases(panels(24, 24)["validation"][:1]), "cpu")[0][:8]
        scores, banks = locate(net, x)
        before = banks.clone()
        for action in ACTIONS:
            tokens, raw = intervene(net, x, scores, banks, action)
            if action in ("single", "dual", "dual_offset", "sham", "sham_offset"):
                ref = {"dual_offset": "offset", "dual": "dual"}.get(action, "single")
                output, logits = predicted(net, x, scores, ref)
                self.assertTrue(torch.equal(output, tokens))
                torch.testing.assert_close(logits, raw)
        self.assertTrue(torch.equal(before, banks))
        self.assertFalse(any(m._forward_hooks for m in net.modules()))

    def test_controls_and_signed_contrasts(self):
        from .reader_erasure_run import ARMS, effects, evaluate
        torch.manual_seed(7690)
        net = Learner(True, 32, 64, 4, 8).eval()
        data = batch(cases(panels(24, 24)["validation"][:2]), "cpu")
        result = evaluate(net, *data[:3])
        self.assertEqual(result["controls"]["scan"], 2)
        self.assertEqual(set(result["scores"]), set(ARMS))
        for row in result["scores"].values():
            self.assertEqual(sum(row["by_request"]), row["answers"])
        flags = {k: torch.full((48,), k == "zero") for k in ARMS}
        changes = effects(flags)
        self.assertEqual(changes["zero-single"]["low"], 48)
        self.assertEqual(changes["dual-zero"]["high"], -48)
        self.assertEqual(changes["zero-current"]["gained"], 48)
