from hashlib import sha256
from io import BytesIO
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_delayed import optimizer
from .structured_extension import STEPS, order, parent, write_state
from .structured_smoke import train
from .structured_teaching import Learner, batch


class Extension(unittest.TestCase):
    def test_pinned_blocks(self):
        ids = order(7310, False, 1024)
        self.assertEqual(len(ids), 8*98304)
        self.assertEqual(STEPS[19:], tuple(range(49152, 98305, 6144)))
        for name in ("continue", "full_ft"):
            prior = parent(name, ids)
            self.assertEqual([r["step"] for r in prior["rows"]], list(STEPS[:20]))
        ids[10000] = -1
        with self.assertRaisesRegex(ValueError, "order"):
            parent("continue", ids)

    def test_checkpoint_stream(self):
        torch.manual_seed(21)
        data = batch([r["original"] for r in panels(24, 24)["practice"][:8]], "cpu")
        net = Learner(True, 32, 64, 4, 4)
        net.taught = True
        opt = optimizer(net)
        train(net, opt, data)
        buf = BytesIO()
        result = write_state(net, opt, 1, {"branch": "continue"}, "cpu", buf)
        self.assertEqual(result["sha256"], sha256(buf.getvalue()).hexdigest())
        self.assertEqual(result["model"], identity(net))
        buf.seek(0)
        state = torch.load(buf, weights_only=True)
        self.assertEqual(state["next_example"], 8)
        train(net, opt, data)
        other = Learner(True, 32, 64, 4, 4)
        other.load_state_dict(state["net"])
        other.taught = state["taught"]
        resumed = optimizer(other)
        resumed.load_state_dict(state["opt"])
        torch.set_rng_state(state["cpu"])
        train(other, resumed, data)
        self.assertEqual(identity(net), identity(other))
        self.assertTrue(full_match(opt.state_dict(), resumed.state_dict()))
