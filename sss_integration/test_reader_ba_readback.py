from io import BytesIO
import unittest

import torch

from .dnpa_probe import identity
from .reader_ba_readback import validate_checkpoint
from .reader_compose import Composer
from .reader_credit import stream_checkpoint
from .structured_delayed import optimizer
from .structured_horizon import snapshot


class IndependentCheckpoint(unittest.TestCase):
    def test_even_resealed_moment_damage(self):
        net = Composer(True, 32, 64, 4, 8)
        opt = optimizer(net)
        for param in net.parameters():
            param.grad = torch.ones_like(param)
        opt.step()
        cfg = dict(cell="packet_answer", parameters=sum(p.numel() for p in net.parameters()))
        record = dict(design=cfg, rows=[dict(model=identity(net), step=1)])
        state = snapshot(net, opt, cfg, record, "cpu")

        def verify():
            sink = BytesIO()
            pin = stream_checkpoint(state, sink)
            validate_checkpoint(sink.getvalue(), dict(record, sha256=pin), mini=True)

        verify()
        first = next(iter(state["opt"]["state"].values()))
        first["step"].add_(1)
        with self.assertRaisesRegex(ValueError, "AdamW"):
            verify()
        first["step"].sub_(1)
        first["exp_avg_sq"].fill_(-1)
        with self.assertRaisesRegex(ValueError, "moment"):
            verify()
        with self.assertRaisesRegex(ValueError, "digest"):
            validate_checkpoint(b"short", dict(record, sha256="0"*64), mini=True)
