"""Check actual token capture, unchanged routing and the frozen caller on practice data."""

from copy import deepcopy
from importlib.util import find_spec
from pathlib import Path
import unittest
from unittest.mock import patch

from sss.suites.ascii_school.reader_rehearse import ARMS, ASSISTED, SEEDS, SPLITS, START, assigned
from tools.residual import reader_prefer_verify as v


def fixture():
    seed = SEEDS[0]
    ref = dict(seed=seed, arms={})
    for wave in range(3):
        name = assigned(seed, wave)
        rows, saved = [], []
        for t in ASSISTED:
            model = f"{wave*100000+t:064x}"
            saved.append(dict(offset=t, model=model, sha256=f"{wave*100000+t+1:064x}", size=365492435))
            rows.append(dict(offset=t, model=model, step=START+t, native=dict.fromkeys(SPLITS),
                             assisted=dict.fromkeys(SPLITS)))
        ref["arms"][name] = dict(wave=wave, rows=rows, snapshots=saved)
    parts = []
    for name in ARMS:
        for t in ASSISTED:
            attrs, _ = v.source(ref, name, t)
            row = dict(**attrs, timing=dict.fromkeys(v.CLOCKS, 1.), elapsed=12., peak=100,
                       scores={p: {} for p in SPLITS})
            parts.append(dict(**v.pins(ref), record=row))
    return ref, parts


class Alignment(unittest.TestCase):
    def test_exact_census(self):
        ref, parts = fixture()
        with patch.object(v, "verify_panel", side_effect=lambda score, *_: score):
            report = v.join(reversed(parts), ref)
            for name in ARMS:
                self.assertEqual([r["step"] for r in report["arms"][name]], [73728, 76800])
            for bad in (parts[:-1], parts+[parts[-1]]):
                with self.assertRaises(ValueError):
                    v.join(bad, ref)
            for key, value in (("wave", 2), ("step", 1), ("peak", 0), ("elapsed", 4.9),
                               ("model", "a"*64), ("sha256", "0"*64), ("raw", [])):
                wrong = deepcopy(parts)
                wrong[0]["record"][key] = value
                with self.assertRaises(ValueError, msg=key):
                    v.join(wrong, ref)
            for key, value in (("batch", 16), ("precision", "fp16"), ("deterministic", 1)):
                wrong = deepcopy(report)
                wrong["stack"][key] = value
                with self.assertRaises(ValueError):
                    v.verify(wrong, ref)


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class Capture(unittest.TestCase):
    def setUp(self):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration import reader_prefer as p
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        self.pairs = panels()["practice"][:8]
        self.bank = p.aligned(p.prepare({"validation": self.pairs}, False)["validation"])
        self.net, _ = p.initialized(7612, True, "cpu", True)
        self.net.eval()

    def test_capture_both_spellings_and_each_emitted_token(self):
        import torch
        from sss_integration import reader_prefer as p
        from sss_integration.reader_signal_probe import native_decode
        with torch.inference_mode():
            for x, op in p.spellings(self.pairs, self.bank):
                raw = native_decode(self.net, x, op, "cpu")
                pred, a, b = p.capture(self.net, x, op, "cpu")
                costs = p.costs(pred[0].tolist(), a.tolist(), b.tolist())
                self.assertTrue(all(torch.equal(a, b) for a, b in zip(raw, pred, strict=True)))
                self.assertEqual(len(costs), 768)
                logits = self.net(x[:32], op[:32])[-1][0][:, 0]
                second = self.net(x[:32], op[:32], logits.argmax(-1))[-1][0][:, 1]
                nll = sum(-a.double().log_softmax(-1).amax(-1) for a in (logits, second))
                for a, b in zip(costs[:32], nll.tolist(), strict=True):
                    self.assertAlmostEqual(a, b, places=12)
                with self.assertRaises(ValueError):
                    p.capture(self.net, x[:-1], op[:-1], "cpu")

    def test_original_and_caller_and_wrong_bits(self):
        import torch
        from sss_integration import reader_prefer as p
        from sss_integration.reader_rehearse_probe import compare
        from sss_integration.reader_signal_probe import native_decode
        split, t = "validation", ASSISTED[0]
        with torch.inference_mode():
            direct = native_decode(self.net, *self.bank[:2], "cpu")
            native, hits = p.combined(direct, *self.bank[2:])
            assisted = compare(self.net, "cpu", self.bank, direct)
            row = dict(offset=t, native={split: native}, assisted={split: assisted})
            flags = {(t, split, m): bytes(v.tolist()) for m, v in hits.items()}
            result = p.observe(self.net, self.pairs, "cpu", row, split, flags, {})
            self.assertEqual(v.verify_panel(result, native, assisted), result)
            flags[t, split, "BA"] = bytes(x ^ 1 for x in flags[t, split, "BA"])
            with self.assertRaisesRegex(ValueError, "membership"):
                p.observe(self.net, self.pairs, "cpu", row, split, flags, {})

    def test_capture_passes_only_the_requested_prior_root(self):
        from sss_integration import reader_prefer as p
        root, old = Path("current"), Path("old")
        for chosen in (None, old):
            with patch.object(p, "protocol") as protocol, patch.object(p, "panels", return_value={}), \
                    patch.object(p, "inputs_and_reference", side_effect=ValueError("boundary")) as inputs, \
                    patch.object(p, "clock", return_value=0.), patch.object(p, "torch") as runtime:
                runtime.__version__ = p.STACK["torch"]
                runtime.get_default_dtype.return_value = runtime.float32
                runtime.cuda.device_count.return_value = 1
                runtime.cuda.get_device_name.return_value = "Tesla P4"
                with self.assertRaisesRegex(ValueError, "boundary"):
                    p.run(root, 7612, 0, ASSISTED[0], Path("arm"), 3, prior_root=chosen)
                protocol.assert_called_once_with(root)
                inputs.assert_called_once_with(root, 7612, {}, chosen)

    def test_training_mode_rejected(self):
        from sss_integration import reader_prefer as p
        with self.assertRaises(ValueError):
            p.capture(self.net.train(), *self.bank[:2], "cpu")
