import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import torch

from sss.records import canonical, digest, file_sha256
from sss_integration.ascii_school_cuda import load_checkpoint, save_checkpoint
from sss_integration.lookup_contract import seal
from sss_integration.lookup_fork import create_fork, same_tree, verify_fork


class LookupForkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.candidate = "b" * 64
        self.meta = {"round": 512, "step": 32768, "candidate": {"candidate_sha256": self.candidate},
                     "contract": "8" * 64, "initial": "9" * 64, "passed": ["fixture"], "protected": ["fixture"],
                     "tokens": 100, "seconds": 12.5, "cursors": {}}
        packet = {"meta": self.meta, "weights": {"w": torch.tensor([1.0, 2.0])},
                  "optimizer": {"state": {0: {"step": torch.tensor(32768.), "m": torch.tensor([3.0])}},
                                "param_groups": [{"params": [0], "lr": 0.1}]}}
        checkpoint = self.source / "slot0.pt"
        torch.save(packet, checkpoint)
        checkpoint_pin = file_sha256(checkpoint)
        (self.source / "slot0.sha256").write_text(checkpoint_pin + "  slot0.pt\n")
        (self.source / "head.json").write_bytes(canonical({"slot": "slot0", "digest": digest(self.meta)}))
        (self.source / "baseline.json").write_bytes(canonical({"initial": self.meta["initial"]}))
        names = ["baseline.json", "head.json", "slot0.pt", "slot0.sha256"]
        for n in range(1, 513):
            folder = self.source / f"r{n:06d}"
            folder.mkdir()
            assessment = {"passed": self.meta["passed"],
                          "row": {k: self.meta[k] for k in ("round", "tokens", "seconds")}}
            (folder / "assessment.json").write_text(json.dumps(assessment))
            (folder / "training.json").write_text("{}")
            names.extend([f"r{n:06d}/assessment.json", f"r{n:06d}/training.json"])
        for name in names:
            (self.source / name).chmod(0o400)
        manifest = self.source / "source.sha256"
        manifest.write_text("".join(f"{file_sha256(self.source / name)}  {name}\n" for name in names))
        manifest.chmod(0o400)
        self.manifest = file_sha256(manifest)
        for folder in self.source.glob("r??????"):
            folder.chmod(0o500)
        self.source.chmod(0o500)
        receipt = {
            "schema": 1, "source_revision": "a" * 40, "rounds": [513, 514], "parent_end": 512,
            "parents": [{"seed": seed, "candidate": c * 64,
                         "checkpoint": checkpoint_pin if seed == 4201 else "e" * 64,
                         "manifest": self.manifest if seed == 4201 else "f" * 64,
                         "policy": "1" * 64, "plan": "2" * 64}
                        for seed, c in zip((4201, 4202, 4203), "bcd")],
            "protected_ids_digest": "3" * 64, "practice_exclusion_digest": "4" * 64,
            "panel_digests": {"lookup-diversity-retained-v1": "5" * 64,
                              "513": "6" * 64, "514": "7" * 64},
        }
        self.contract = self.root / "contract.json"
        self.pin = seal(self.contract, receipt)
        self.dest = self.root / "fork"
        self.checkpoint_pin = checkpoint_pin
        # The tiny fixture exercises real archive/view and checkpoint operations;
        # model reconstruction and historical scoring are independently mocked.
        self.history = patch("sss_integration.lookup_fork.read_run",
                             return_value=(self.meta["initial"], [{"candidate": self.candidate}]))
        self.packet = patch("sss_integration.lookup_fork.verify_packet",
                            return_value={"checkpoint": checkpoint_pin, "candidate": self.candidate})
        self.disk = patch("shutil.disk_usage", return_value=SimpleNamespace(free=100_000_000_000))
        self.history.start(); self.packet.start(); self.disk.start()

    def tearDown(self):
        self.disk.stop(); self.packet.stop(); self.history.stop()
        self.source.chmod(0o700)
        for folder in self.source.glob("r??????"):
            folder.chmod(0o700)
        self.tmp.cleanup()

    def create(self):
        return create_fork(self.source, self.dest, self.contract, self.pin, 4201, "control", "a" * 40)

    def test_fork_keeps_independent_identical_weights_and_optimizer(self):
        result = self.create()
        self.assertEqual(result, verify_fork(self.source, self.dest, self.contract, self.pin,
                                             4201, "control", "a" * 40))
        self.assertFalse((self.dest / "slot0.pt").samefile(self.source / "slot0.pt"))
        self.assertEqual((self.source / "slot0.pt").stat().st_nlink, 1)
        parent = load_checkpoint(self.source / "slot0.pt")
        child = load_checkpoint(self.dest / "slot0.pt")
        self.assertTrue(same_tree(parent["weights"], child["weights"]))
        self.assertTrue(same_tree(parent["optimizer"], child["optimizer"]))
        self.assertEqual(file_sha256(self.source / "slot0.pt"), self.checkpoint_pin)
        with self.assertRaises(ValueError):
            self.create()

    def test_rejects_changed_optimizer_even_with_valid_sidecar(self):
        self.create()
        child = load_checkpoint(self.dest / "slot0.pt")
        child["optimizer"]["state"][0]["m"][0] += 1
        save_checkpoint(self.dest, "slot0", child, 0)
        with self.assertRaisesRegex(ValueError, "Fork state mismatch"):
            verify_fork(self.source, self.dest, self.contract, self.pin, 4201, "control", "a" * 40)

    def test_wrong_revision_is_rejected_before_destination_creation(self):
        with self.assertRaisesRegex(ValueError, "Wrong source revision"):
            create_fork(self.source, self.dest, self.contract, self.pin, 4201, "control", "c" * 40)
        self.assertFalse(self.dest.exists())

    def test_disk_floor_is_checked_before_destination_creation(self):
        with patch("shutil.disk_usage", return_value=SimpleNamespace(free=55_000_000_000)):
            with self.assertRaisesRegex(ValueError, "Insufficient checkpoint reserve"):
                self.create()
        self.assertFalse(self.dest.exists())

    def test_missing_or_changed_fork_receipt_is_rejected(self):
        self.create()
        receipt = self.dest / "fork.json"
        receipt.chmod(0o600)
        receipt.write_text("changed")
        receipt.chmod(0o400)
        with self.assertRaisesRegex(ValueError, "Fork receipt mismatch"):
            verify_fork(self.source, self.dest, self.contract, self.pin, 4201, "control", "a" * 40)
        receipt.unlink()
        with self.assertRaisesRegex(ValueError, "Missing fork receipt"):
            verify_fork(self.source, self.dest, self.contract, self.pin, 4201, "control", "a" * 40)


if __name__ == "__main__":
    unittest.main()
