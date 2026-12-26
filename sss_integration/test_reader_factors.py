import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import torch

from sss.records import digest
from .reader_address import order, run as diagonal
from .reader_factors import run


class Factors(unittest.TestCase):
    def test_paired_assignment_and_checkpoint(self):
        with TemporaryDirectory() as root:
            d = Path(root)
            cell = "packet_route"
            with self.assertRaises(ValueError):
                run(d/"repeat", cell, 7612, 7612, "cpu", True)
            reference = diagonal(d/"original", cell, 7612, "cpu", True)
            buf = BytesIO()
            new = run(d/"different", cell, 7612, 7613, "cpu", True, buf)
            other = run(d/"other", cell, 7614, 7613, "cpu", True)
            buf.seek(0)
            state = torch.load(buf, weights_only=True, map_location="cpu")
            self.assertEqual(state["design"], new["design"])
            self.assertEqual(state["cursor"], 2)
            self.assertEqual(state["model"], new["rows"][-1]["model"])
            a, b, c = (r["design"] for r in (reference, new, other))
            self.assertEqual(b["order"], digest(order(7613)[:16]))
            self.assertEqual(b["order"], c["order"])
            self.assertNotEqual(b["order"], a["order"])
            self.assertEqual(a["initial"], b["initial"])
            self.assertNotEqual(c["initial"], b["initial"])
            self.assertEqual(reference["rows"][0]["scores"], new["rows"][0]["scores"])
            self.assertNotEqual(reference["rows"][-1]["model"], state["model"])
            for k in ("tables", "practice", "metrics", "tokens", "parameters"):
                self.assertEqual(a[k], b[k])
                self.assertEqual(b[k], c[k])
