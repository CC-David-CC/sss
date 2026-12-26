import tempfile
import unittest
from pathlib import Path

import torch

from sss.suites.ascii_school.structured_teaching import MASK, panels
from .structured_corruption import run, transform
from .structured_teaching import batch


class Control(unittest.TestCase):
    def test_corruption_and_equivalent_reordering(self):
        data = batch([g["original"] for g in panels(24, 0)["practice"]], "cpu")
        x, y, pos, _ = data
        a, b, _, _ = transform(data, "blind", 24, 1)
        self.assertTrue((a[:, :-1] == MASK).all())
        self.assertTrue(torch.equal(b, y))
        a, b, _, _ = transform(data, "shuffled", 12, 1)
        self.assertTrue(torch.equal(a[:, :2], x[:, :2]))
        self.assertTrue(torch.equal(a[12, 2:-1], x[23, 2:-1]))
        self.assertTrue(torch.equal(a[0, 2:-1], x[11, 2:-1]))
        self.assertTrue(torch.equal(b, y))
        a, b, p, labels = transform(data, "reorder", 24, 1)
        self.assertFalse(torch.equal(pos, p))
        facts = a[:, 2:-1].reshape(24, 24, 4)
        self.assertTrue(torch.equal(facts[torch.arange(24), p, 3], y[:, 0]))
        self.assertTrue(torch.equal(facts[:, :, :2] == a[:, None, :2], labels))
        with self.assertRaises(ValueError):
            transform(data, "wrong", 24, 1)

    def test_independent_seeds_and_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            def trial(seed, order, arm):
                return run(Path(tmp)/arm, "packet", seed, order, arm, "cpu", mini=True)
            a = trial(7311, 7310, "clean")
            b = trial(7311, 7311, "blind")
            c = trial(7310, 7311, "shuffled")
            self.assertEqual(a["design"]["initial"], b["design"]["initial"])
            self.assertNotEqual(a["design"]["order"], b["design"]["order"])
            self.assertEqual(c["design"]["order"], b["design"]["order"])
            self.assertNotEqual(c["design"]["initial"], b["design"]["initial"])
            for r in (a, b, c):
                self.assertEqual(r["rows"][-1]["controls"]["blind"]["groups"], 0)
