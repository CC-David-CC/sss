"""Exercise the extra block verifier on the shapes of two historical receipts."""

from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_order import block_plan
from sss.suites.ascii_school.reader_substeps_order_retention import BASE, STEP, blocks, plan
from tools.residual.reader_substeps_fields import ROOT
from tools.residual.reader_substeps_order_extension import CHECKPOINTS, verify
from .test_reader_substep_phase import reference


def fixture(end, ref):
    run = json.loads((ROOT/f"compare-7612-packet-staged-{end}.json").read_bytes())
    block = [7612, 7612, 1, end]
    order = (block_plan if end == 49152 else plan)(*block)
    run["design"].update(schedule="order", block=block, stream=7612, phase=1, task="C",
                         rng=ref["rng"], order=digest(order))
    run["archive"]["run_sha256"] = "5"*64
    return run


class OrderExtension(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = reference()
        cls.first, cls.mid, cls.last = (fixture(end, cls.ref) for end in (49152, 61440, 73728))
        cls.cell = (7612, 7612, 1)

    def test_base_registration(self):
        cells = [b[:3] for b in blocks() if b[-1] == BASE+STEP]
        self.assertEqual(list(CHECKPOINTS), cells)
        self.assertEqual(len(set(CHECKPOINTS.values())), 12)
        for cell, pin in CHECKPOINTS.items():
            name = "-".join(map(str, (*cell, BASE)))
            report = json.loads((ROOT/f"order-{name}.json").read_bytes())
            self.assertEqual(report["design"]["block"], [*cell, BASE])
            self.assertEqual(report["sha256"], pin)
            self.assertEqual(report["archive"]["sha256"], pin)

    def test_both_boundaries(self):
        with patch.dict(CHECKPOINTS, {self.cell: self.first["sha256"]}):
            for current, prior in ((self.mid, self.first), (self.last, self.mid)):
                self.assertIs(verify(current, prior, self.ref), current)
                for change in (dict(order="4"*64), dict(phase=2), dict(parent="8"*64)):
                    bad = dict(current, design=dict(current["design"], **change))
                    with self.assertRaises(ValueError):
                        verify(bad, prior, self.ref)
                with self.assertRaisesRegex(ValueError, "Private data"):
                    verify(dict(current, groups=[0]), prior, self.ref)

    def test_unregistered_and_repeated_ancestor(self):
        with patch.dict(CHECKPOINTS, {self.cell: "1"*64}):
            for current, prior in ((self.mid, self.first), (self.last, self.mid)):
                with self.assertRaisesRegex(ValueError, "order checkpoint"):
                    verify(current, prior, self.ref)
        with patch.dict(CHECKPOINTS, {self.cell: self.first["sha256"]}):
            repeated = deepcopy(self.last)
            repeated["sha256"] = repeated["archive"]["sha256"] = self.first["sha256"]
            with self.assertRaisesRegex(ValueError, "order checkpoint"):
                verify(repeated, self.mid, self.ref)
