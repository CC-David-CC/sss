"""Exercise full AdamW continuation without full-size MoE allocations."""

from pathlib import Path
import json
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
import torch
from sss_integration.ascii_school_cuda import Host, PROFILES, Model, identity, make_opt
from sss_integration.ascii_school_checkpoint import inspect


class Shards(unittest.TestCase):
    def test_resume(self):
        shape = (1, 16, 32, 4, 2, 2, 1)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(PROFILES, fixture=shape):
            root = Path(tmp)
            h = Host.__new__(Host)
            h.round = 128
            h.step = 1
            h.spec = dict(profile="fixture", shape=shape)
            h.school = NS(tree=NS(identity="tree"))
            h.args = NS(
                run=root,
                scratch=root / "other",
                moments=root / "adam",
                profile="fixture",
            )
            h.net = Model(*shape)
            h.opt = make_opt(h.net, 0.001)

            def step(net, opt):
                opt.zero_grad(set_to_none=True)
                sum(p.square().mean() for p in net.parameters()).backward()
                opt.step()

            step(h.net, h.opt)
            h.last = dict(candidate_sha256=identity(h.net))
            meta = dict(round=128, step=1, candidate=h.last, cursors={"ascii.count": 9})
            with patch(
                "sss_integration.ascii_school_cuda.shutil.disk_usage",
                return_value=NS(free=100 << 30),
            ):
                h.checkpoint(research=meta)
            path = root / "round128.json"
            state = inspect(path, h.args.scratch, h.args.moments, resume=True)
            self.assertEqual(state["meta"], meta)
            fresh = Model(*shape)
            opt = make_opt(fresh, 0.001)
            fresh.load_state_dict(state["weights"])
            opt.load_state_dict(state["optimizer"])
            step(h.net, h.opt)
            step(fresh, opt)
            self.assertEqual(identity(h.net), identity(fresh))
            data = json.loads(path.read_bytes())
            data["research"]["cursors"] = {}
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Research state"):
                inspect(path, h.args.scratch, h.args.moments, resume=True)
