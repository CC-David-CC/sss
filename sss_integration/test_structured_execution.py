import unittest

import torch

from itertools import islice

from sss.suites.ascii_school.structured_schedule import BLOCK, stream
from sss.suites.ascii_school.structured_teaching import panels
from .structured_execution import compare, evaluate, loaders, read, replay
from .structured_teaching import Learner


class Execution(unittest.TestCase):
    def test_layout_and_state(self):
        groups = panels()["practice"]
        packed = bytearray(b"".join(islice(stream(), BLOCK)))
        data = loaders(groups, packed, 7310)
        reference = replay(7310, data["indexed"], True)
        self.assertEqual(data["packed"][0][0].stride(), (100, 1))
        self.assertEqual(reference["stride"], [99, 1])
        for k in ("packed", "clean", "replay"):
            self.assertEqual(replay(7310, data[k], True)["rows"], reference["rows"])
        self.assertNotEqual(reference["rows"][0]["moments"], reference["rows"][1]["moments"])
        wrong = packed.copy()
        for j in range(0, len(wrong), 100):
            wrong[j+98] = 10
        with self.assertRaises(ValueError):
            loaders(groups, wrong, 7310)

    def test_scoring_and_shift(self):
        torch.manual_seed(17)
        net = Learner(True, 32, 64, 4, 8).eval()
        result = evaluate(net, panels(24, 24)["validation"])
        self.assertEqual(result["scan"], 24)
        self.assertEqual(result["controls"]["dynamic_wrong"], 0)
        self.assertTrue(result["replay"])
        self.assertEqual(result["large"]["groups"]-result["small"]["groups"], result["gained"]-result["lost"])
        a = read(net, torch.zeros(8, 99, dtype=torch.long), 8)
        b = [t.clone() for t in a]
        b[0][0, 2, (int(b[0][0, 2].argmax())+1) % 32] += 100
        delta = compare(a, b)
        self.assertEqual(delta["symbol"]["changed"], [0, 0, 1, 0])
        self.assertEqual(delta["stop"]["changed"], 0)
        b[3][0, 0, 0] = torch.nan
        with self.assertRaises(ValueError):
            compare(a, b)
