from io import BytesIO
import unittest

import torch

from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_continuation import PREVIOUS, STEPS, restore
from .structured_delayed import optimizer
from .structured_extension import write_state
from .structured_smoke import restart, train
from .structured_teaching import Learner, batch


class Continued(unittest.TestCase):
    def test_a_second_split_with_nonempty_adam(self):
        calls = panels(24, 24)["practice"]
        batches = [batch([g["original"] for g in calls[i:i+8]], "cpu") for i in (0, 8, 16)]
        torch.manual_seed(7310)
        self.assertEqual(STEPS, tuple(range(PREVIOUS[-1]+6144, 147457, 6144)))
        for name, cursor in (("continue", 1), ("full_ft", 769)):
            design = dict(branch=name)
            net = Learner(True, 32, 64, 4, 4)
            net.taught = name == "continue"
            opt = optimizer(net)
            train(net, opt, batches[0])
            buf = BytesIO()
            write_state(net, opt, cursor, design, "cpu", buf)
            buf.seek(0)
            saved = torch.load(buf, map_location="cpu", weights_only=True)
            for data in batches[1:]:
                train(net, opt, data)
            other = Learner(True, 32, 64, 4, 4)
            resumed = restore(other, saved, design, cursor, "cpu")
            self.assertEqual(restart(other, resumed, batches[1:], "cpu")["model"], identity(net))
            for data in batches[1:]:
                train(other, resumed, data)
            self.assertEqual(identity(net), identity(other))
            self.assertTrue(full_match(opt.state_dict(), resumed.state_dict()))
            saved["next_example"] += 8
            with self.assertRaises(ValueError):
                restore(other, saved, design, cursor, "cpu")
