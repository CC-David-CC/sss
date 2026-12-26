import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.chat import CALL, END_TURN
from sss.suites.ascii_school.t3_lookup import lookup_panel
from .ascii_t3_lookup import INITIAL, evaluate, load, normalize
from sss.records import file_sha256


class Evaluation(unittest.TestCase):
    def test_ignore_suffix_after_stop(self):
        self.assertEqual(normalize(torch.tensor([[CALL, END_TURN, 52, 51]])).tolist(),
                         [[CALL, END_TURN, -1, -1]])

    def test_steps_do_not_condition_generation_on_answer(self):
        pairs = lookup_panel("validation", False)[:6]
        expected = torch.tensor([list(x) for x, _ in pairs])
        widths = []

        def oracle(_, x, loops, k):
            # Margin evaluation also supplies the competing target prefix.
            if len(widths) < 7:
                self.assertTrue(torch.equal(x, expected[:, :x.size(1)]))
            else:
                self.assertTrue(torch.equal(x[:, :-6], expected[:, :-7]))
            widths.append(x.size(1))
            out = torch.zeros(len(x), x.size(1), 128)
            for i in range(x.size(1)):
                out[torch.arange(len(x)), i, expected[:, i+1]] = 10
            return out

        with patch("sss_integration.ascii_t3_lookup.repeated", side_effect=oracle):
            result = evaluate(None, 3, pairs, "cpu")
        self.assertEqual(widths[:7], list(range(expected.size(1)-7, expected.size(1))))
        self.assertEqual(result["groups"], 1)
        for key, edit in result["edits"].items():
            self.assertEqual(edit["both"], 1)
            self.assertEqual(edit["flips"], int(key in ("key", "needed")))
            if "directional" in edit:
                self.assertEqual(edit["directional"], 1)

    def test_pinned_endpoints(self):
        meta = dict(initial=INITIAL[5211], round=16, step=1024, candidate=dict(candidate_sha256="a"*64),
                    depth_screen=dict(forward=3, backward=2, physical=8, precision="fp32"))
        with TemporaryDirectory() as tmp, patch("sss_integration.ascii_t3_lookup.load_checkpoint",
                return_value=dict(meta=meta, weights={})), patch("sss_integration.ascii_t3_lookup.new_model"), patch(
                "sss_integration.ascii_t3_lookup.identity", return_value="a"*64) as identify:
            path = Path(tmp) / "slot0.pt"
            path.write_bytes(b"fixture")
            path.chmod(0o400)
            sig = path.with_suffix(".sha256")
            sig.write_text(file_sha256(path)+"  slot0.pt\n")
            sig.chmod(0o400)
            self.assertEqual(load(path, 5211, 2)[1], "a"*64)
            with self.assertRaisesRegex(ValueError, "treatment"):
                load(path, 5211, 2, round_number=32)
            meta["round"] = 32
            with self.assertRaisesRegex(ValueError, "treatment"):
                load(path, 5211, 2, round_number=32)
            meta["step"] = 2048
            with self.assertRaisesRegex(ValueError, "treatment"):
                load(path, 5211, 2)
            with self.assertRaisesRegex(ValueError, "pin"):
                load(path, 5211, 2, round_number=32)
            pin = Path(tmp) / "endpoint.json"
            expected = dict(round=32, step=2048, candidate="a"*64, checkpoint=file_sha256(path), seed=5211, k=2)
            for key in expected:
                pin.write_text(json.dumps(dict(expected, **{key: "invalid"})))
                pin.chmod(0o400)
                with self.assertRaisesRegex(ValueError, "pin"):
                    load(path, 5211, 2, round_number=32)
                pin.chmod(0o600)
            pin.write_text(json.dumps(expected))
            pin.chmod(0o400)
            self.assertEqual(load(path, 5211, 2, round_number=32)[1], "a"*64)
            identify.return_value = "b"*64
            with self.assertRaisesRegex(ValueError, "Candidate mismatch"):
                load(path, 5211, 2, round_number=32)
