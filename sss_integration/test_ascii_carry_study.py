import tempfile
import unittest
from pathlib import Path

import torch

from sss.records import canonical, digest, file_sha256

from .ascii_carry_study import check_opt, committed, inputs_signature
from .ascii_school_cuda import make_opt, save_checkpoint


class CarryStudyTests(unittest.TestCase):
    def test_paired_masks_and_order(self):
        first = {"tokens": b"ab", "targets": b"bc", "mask": b"01", "lesson_id": "1"}
        second = dict(first, lesson_id="2")
        key = inputs_signature([first, second])
        self.assertNotEqual(key, inputs_signature([second, first]))
        self.assertNotEqual(key, inputs_signature([dict(first, mask=b"11"), second]))

    def test_opt_inheritance(self):
        net = torch.nn.Linear(4, 2)
        opt = make_opt(net, 0.00055)
        net(torch.ones(4)).sum().backward()
        opt.step()
        for st in opt.state.values():
            st["step"].fill_(16384)
        check_opt(opt, 16384)
        opt.param_groups[0]["weight_decay"] = 0.0
        with self.assertRaises(ValueError):
            check_opt(opt, 16384)

    def test_round_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            link = digest({})
            (root / "conversion.json").write_bytes(canonical({}))
            folder = root / "r000257"
            folder.mkdir()
            for k in ("training", "assessment"):
                (folder / (k + ".json")).write_bytes(canonical({}))
            chain = digest([link, link, link])
            meta = {"round": 257, "step": 257 * 64, "contract": "run", "chain": chain}
            packet = {
                "meta": meta,
                "q4": {"committed": meta["step"]},
                "weights": {},
                "optimizer": {},
                "rng": torch.get_rng_state(),
                "cuda_rng": torch.get_rng_state(),
            }
            save_checkpoint(root, "slot1", packet, 0)
            with self.assertRaises(FileNotFoundError):
                committed(root, "run")
            head = {
                "round": 257,
                "slot": "slot1",
                "sha256": file_sha256(root / "slot1.pt"),
                "digest": digest(meta),
            }
            (root / "head.json").write_bytes(canonical(head))
            self.assertEqual(committed(root, "run")[0], head)
            with self.assertRaises(ValueError):
                committed(root, "other")
            (folder / "training.json").write_text("[]")
            with self.assertRaises(ValueError):
                committed(root, "run")
            (root / "slot1.pt").write_text("broken")
            with self.assertRaises(ValueError):
                committed(root, "run")
