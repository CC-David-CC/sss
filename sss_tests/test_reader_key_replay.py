"""Receipt and pre-intervention replay gates using synthetic files and a small CPU reader."""

from copy import deepcopy
from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


@unittest.skipUnless(find_spec("torch"), "optional torch adapter")
class KeyReplay(unittest.TestCase):
    def test_receipt_and_checkpoint_identity(self):
        from sss.suites.ascii_school.reader_key_rank import readings
        from sss_integration.reader_key_replay import sealed
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        grid = readings(root)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for (step, seed), expected in grid.items():
                size = expected["archive"]["size"]
                receipt = f"{expected['sha256']} {size}\n"
                (folder/"ready").write_text(receipt)
                (folder/"archive.ok").write_text(receipt)
                checked = {k: v for k, v in expected.items() if k != "archive"}
                (folder/"aggregate.checked").write_text(json.dumps(checked))
                private = {k: expected[k] for k in ("sha256", "design", "rows")}
                (folder/"run.json").write_text(json.dumps(private))
                if step == 52224:
                    with self.assertRaisesRegex(ValueError, "registered reader"):
                        sealed(folder, expected)
                    expected = deepcopy(expected)
                    expected["archive"]["run_sha256"] = sha256((folder/"run.json").read_bytes()).hexdigest()
                self.assertEqual(sealed(folder, expected), (private, size))
                with self.assertRaisesRegex(ValueError, "archive"):
                    sealed(folder, grid[49152 if step == 52224 else 52224, seed])
                (folder/"ready").write_text(receipt+"0")
                with self.assertRaisesRegex(ValueError, "archive"):
                    sealed(folder, expected)

    def test_native_before_diagnostic(self):
        import torch
        from sss.suites.ascii_school.reader_substeps import panels
        from sss_integration.dnpa_probe import identity
        from sss_integration.reader_compose import Composer
        from sss_integration.reader_key_replay import replay
        from sss_integration.reader_substeps_eval import prepare_tests, probe
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        self.addCleanup(torch.set_rng_state, torch.get_rng_state())
        torch.set_num_threads(1)
        torch.manual_seed(41)
        net = Composer(True, 32, 64, 4, 8).eval()
        original = identity(net)
        cases = panels()["practice"]
        data = {name: cases[i:i+1] for i, name in enumerate(("practice", "validation", "fresh"))}
        expected = probe(net, prepare_tests(data), "cpu", True)
        bad = deepcopy(expected)
        bad["practice"]["native"]["cells"]["omitted"]["groups"][0] ^= 1
        with patch("sss_integration.reader_key_replay.diagnose") as intervention:
            with self.assertRaisesRegex(ValueError, "Unmodified"):
                replay(net, data, "cpu", bad)
            intervention.assert_not_called()
        result, masks = replay(net, data, "cpu", expected)
        self.assertEqual(identity(net), original)
        self.assertEqual(set(result["scores"]), {"validation", "fresh"})
        self.assertNotIn("groups", json.dumps(result, allow_nan=False))
        for panel in result["scores"]:
            self.assertGreater(result["diagnostic_s"][panel], 0)
            self.assertEqual(masks[panel]["BA"]["self_full"]["strict"],
                             expected[panel]["reuse"]["30"]["free"]["omitted"]["groups"])
