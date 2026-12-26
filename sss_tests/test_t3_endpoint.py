import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest, file_sha256
from tools.residual.t3_endpoint import pin


class Endpoint(unittest.TestCase):
    def test_seal_checks_full_history_and_copy(self):
        with TemporaryDirectory() as folder:
            run = Path(folder)
            copy = run / "copy"
            copy.mkdir()
            for directory in (run, copy):
                p = directory / "slot0.pt"
                p.write_bytes(b"fixture")
                p.with_suffix(".sha256").write_text(file_sha256(p)+"  slot0.pt\n")
            (run / "head.json").write_text(json.dumps(dict(slot="slot0")))
            (run / "baseline.json").write_text(json.dumps(dict(depth_screen=dict(
                physical=8, precision="fp32", forward=3, backward=3))))
            for i in range(1, 33):
                sub = run / f"r{i:06d}"
                sub.mkdir()
                (sub / "training.json").write_text(json.dumps(dict(
                    steps=64, examples=2048, selection=digest([i]), candidate_sha256=str(i)*32)))
                (sub / "assessment.json").write_text(json.dumps(dict(row=dict(round=i), selection=[i])))
            x = pin(run, copy, 5212, 3)
            self.assertEqual((x["step"], x["candidate"]), (2048, "32"*32))
            with self.assertRaisesRegex(ValueError, "treatment"):
                pin(run, copy, 5212, 2)
            (run / "r000014/assessment.json").write_text(json.dumps(dict(row=dict(round=14), selection=[8])))
            with self.assertRaisesRegex(ValueError, "history"):
                pin(run, copy, 5212, 3)
