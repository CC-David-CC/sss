from collections import Counter
import unittest

import torch

from sss.suites.ascii_school.dnpa_interference import assignment, select
from sss.suites.ascii_school.dnpa_compose import STEPS, DIFFERENCES
from .dnpa_interference import Views
from .dnpa_compose import Run


class InterferenceTests(unittest.TestCase):
    def test_balance(self):
        for start in range(0, 1536, 192):
            for hop in range(3):
                x = [assignment("practice", i) for i in range(start+hop, start+192, 3)]
                for flag, support in enumerate(DIFFERENCES):
                    cells = Counter((t, pair[flag][0], pair[flag][0] ^ pair[flag][1]) for t, pair in x)
                    self.assertEqual(cells, {(t, q, d): 1 for t in range(2)
                                             for q in range(8) for d in support})
                    for parity in (0, 1):
                        subset = x[parity::2]
                        self.assertEqual(sum(t for t, _ in subset), 16)
                        for r in (0, 1):
                            self.assertEqual(Counter(pair[flag][r] for _, pair in subset),
                                             dict.fromkeys(range(8), 4))

    def test_sibling_intervention(self):
        x = torch.randn(32, 7)
        y = x.clone()
        y[:, :3] *= -1
        for arm in ("ste", "soft"):
            full, mask, shift = [Views(None, 6201, pre+arm, "cpu") for pre in ("", "masked_", "shift_")]
            a = full.predict(x, practice=True)
            torch.testing.assert_close(a, Run(None, 6201, arm, "cpu").predict(x, practice=True))
            torch.testing.assert_close(shift.predict(x, practice=False), a)
            self.assertFalse(torch.equal(shift.predict(x, practice=True), a))
            torch.testing.assert_close(mask.predict(x, practice=False)[:, 1],
                                       mask.predict(y, practice=False)[:, 1])
            self.assertFalse(torch.equal(a[:, 1], full.predict(y, practice=False)[:, 1]))

    def test_pilot(self):
        zero = [dict(step=t, groups=0) for t in STEPS]
        self.assertEqual(select(dict(soft=zero, fixed=zero)), (24, False))
