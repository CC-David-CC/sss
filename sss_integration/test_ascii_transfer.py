import unittest
from pathlib import Path
from types import SimpleNamespace

import torch

from sss.records import digest

from .ascii_packed import PackedSums
from .ascii_precision_path import (
    RATES,
    SUMS,
    PrecisionPath,
    RecordingCodec,
    transfer_plan,
)


def parameters(**values):
    p = {
        "sums": "Q4",
        "rate": "quarter",
        "seed": 4201,
        "arm": "ladder",
        "transfer": True,
        "q2_rule": "nearest-refit",
        "until": 304,
        "run": Path("."),
    }
    return SimpleNamespace(**(p | values))


class TransferTests(unittest.TestCase):
    def test_independent(self):
        plans = set()
        for arm in ("skip2", "ladder", "stay", "skip3", "jump"):
            for rate, value in RATES.items():
                for store in SUMS:
                    plan = transfer_plan(
                        parameters(arm=arm, rate=rate, sums=store, q2_rule=None)
                    )
                    self.assertEqual(plan["rate"], value)
                    self.assertEqual(plan["sums"], store)
                    self.assertEqual(plan["moments"], "BF16")
                    plans.add(digest(plan))
        self.assertEqual(len(plans), 5 * len(RATES) * len(SUMS))
        for values in [
            {"arm": "jump"},
            {"transfer": False},
            {"transfer": False, "rate": "full", "q2_rule": None},
            {"rate": "bad"},
            {"sums": "bad"},
        ]:
            with self.assertRaises(ValueError):
                transfer_plan(parameters(**values))
        self.assertEqual(
            transfer_plan(parameters(transfer=False, until=258))["version"],
            "q2-screen-v1",
        )

    def test_moments_across_stores(self):
        for storage in SUMS:
            a = parameters(sums=storage)
            study = PrecisionPath(a)
            study.config = transfer_plan(a)
            p = torch.nn.Parameter(torch.ones(32))
            opt = torch.optim.AdamW([p], lr=0.00055)
            p.sum().backward()
            opt.step()
            opt.zero_grad(set_to_none=True)
            o = study.bind_sums(opt, fresh=False)
            try:
                self.assertFalse(o.acc)
                for _ in range(2):
                    (2 * p).sum().backward()
                self.assertTrue(torch.equal(o.read(p).float(), torch.full_like(p, 4.0)))
                if storage.startswith("Q"):
                    self.assertIsInstance(o, PackedSums)
                    self.assertEqual(o.acc[p]["data"].nbytes, 32 * int(storage[1]) // 8)
                else:
                    self.assertEqual(
                        o.acc[p].dtype,
                        torch.bfloat16 if storage == "BF16" else torch.float32,
                    )
                o.step()
                self.assertFalse(o.acc)
                self.assertEqual(opt.state[p]["step"].item(), 2)
                for k in ("exp_avg", "exp_avg_sq"):
                    self.assertEqual(opt.state[p][k].dtype, torch.bfloat16)
            finally:
                o.close()

    def test_refitted_stage_preserves_rng(self):
        def new():
            owner = SimpleNamespace(
                args=parameters(),
                h=SimpleNamespace(net=torch.nn.Linear(32, 3, bias=False)),
            )
            return RecordingCodec(owner)

        c = new()
        c.encode()
        c.expand()
        c.switch(2)
        self.assertEqual(c.save()["rule"], "nearest-refit")
        c.encode()
        c.expand()
        d = new()
        d.restore(c.save(), step=272 * 64)
        for width in (3, 4):
            for codec in (c, d):
                codec.switch(width)
                self.assertNotIn("rule", codec.save())
                with torch.no_grad():
                    codec.params["weight"][:, 0].mul_(0.25)
                codec.encode()
                codec.expand()
            self.assertTrue(torch.equal(c.params["weight"], d.params["weight"]))
            self.assertTrue(torch.equal(c.save()["rng"], d.save()["rng"]))
