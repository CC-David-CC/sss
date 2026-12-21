import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import torch

from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school.precision_path import (
    bits,
    chain,
    changes,
    check_head,
    plan,
    validate_meta,
)

from .ascii_precision_path import RecordingCodec


class PathTests(unittest.TestCase):
    def test_phases(self):
        for a, s in [
            ("stay", "111"),
            ("jump", "444"),
            ("skip2", "334"),
            ("skip3", "244"),
            ("ladder", "234"),
        ]:
            self.assertEqual(bits(a, 256), 1)
            self.assertEqual(
                [bits(a, i) for i in range(257, 305)],
                [int(v) for v in s for _ in range(16)],
            )
        for n in [0, 255, 305, 257.5]:
            with self.assertRaises(ValueError):
                bits("stay", n)
        self.assertEqual(
            changes(["a", "b"], ["b", "c"]), {"retained": 1, "lost": 1, "gained": 1}
        )
        with self.assertRaises(ValueError):
            changes(["a", "a"], [])

    def test_switch_and_rng(self):
        def build():
            owner = SimpleNamespace(
                h=SimpleNamespace(net=torch.nn.Linear(32, 4, bias=False)),
                args=SimpleNamespace(seed=4201, arm="ladder"),
            )
            return RecordingCodec(owner)

        q = build()
        q.encode()
        q.expand()
        w = next(iter(q.params.values()))
        x = w.detach().clone()
        self.assertEqual(q.switch(2)["changed"], 0)
        self.assertTrue(torch.equal(w, x))
        self.assertEqual(q.switch(2)["scale_changes"], 0)
        with torch.no_grad():
            w[0, 0] = 0
        q.encode()
        q.expand()
        other = build()
        other.restore(q.save(), step=272 * 64)
        self.assertTrue(torch.equal(w, next(iter(other.params.values()))))
        with self.assertRaises(ValueError):
            build().restore(q.save(), step=273 * 64)
        for obj in (q, other):
            obj.switch(3)
            with torch.no_grad():
                next(iter(obj.params.values()))[:, 2:5].mul_(0.6)
            obj.encode()
            obj.expand()
        self.assertTrue(torch.equal(w, next(iter(other.params.values()))))
        self.assertTrue(torch.equal(q.save()["rng"], other.save()["rng"]))

    def test_torn_history(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            cfg = plan(4201, "ladder")
            (p / "config.json").write_bytes(canonical(cfg))
            (p / "baseline.json").write_bytes(b"{}")
            path = p / "r000257"
            path.mkdir()
            for k in ("training", "assessment"):
                (path / (k + ".json")).write_bytes(b"{}")
            packet = p / "slot1.pt"
            packet.write_bytes(b"committed")
            sig = file_sha256(packet)
            (p / "slot1.sha256").write_text(f"{sig}  slot1.pt\n")
            m = {
                "round": 257,
                "step": 257 * 64,
                "bits": 2,
                "contract": digest(cfg),
                "chain": chain(p, digest(cfg), 257),
            }
            head = {
                "slot": "slot1",
                "round": 257,
                "bits": 2,
                "bytes": 9,
                "digest": digest(m),
                "sha256": sig,
            }
            (p / "head.json").write_bytes(canonical(head))
            self.assertEqual(check_head(p, cfg), head)
            validate_meta(p, head, m, cfg)
            with self.assertRaises(ValueError):
                check_head(p, plan(4201, "jump"))
            (path / "training.json").write_bytes(b"bad")
            with self.assertRaises(ValueError):
                validate_meta(p, head, m, cfg)
            packet.write_bytes(b"tampered!")
            with self.assertRaises(ValueError):
                check_head(p, cfg)
