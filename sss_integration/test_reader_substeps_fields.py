from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_substeps import field
from .dnpa_regularization import full_match
from .reader_address import update
from .reader_ba_long import unpack
from .reader_substeps import run as first
from .reader_substeps_fields import (
    FIELDS, batches, encode, field_bank, initialized, panels, read_frame, run, take, training,
)


class Fields(unittest.TestCase):
    def test_practice_has_only_field_prompt_and_target_changes(self):
        cases = training(panels(), True)
        x, op, y, loc, match = field_bank(cases)
        self.assertIsNone(op)
        for i, prompt in enumerate(FIELDS):
            for j, case in enumerate(cases):
                k = i*len(cases)+j
                tokens, target = field(case, prompt)
                self.assertEqual(tuple(x[k].tolist()), tokens)
                self.assertEqual(tuple(y[k].tolist()), target)
                self.assertTrue(torch.equal(loc[k], loc[j]) and torch.equal(match[k], match[j]))

    def test_moments_cross_task_switch(self):
        seed = 7612
        with TemporaryDirectory() as root, BytesIO() as source, BytesIO() as sink:
            folder = Path(root)
            parent = first(folder/"v", seed, "packet", source, "cpu", mini=True)
            raw = source.getvalue()
            pin = parent["sha256"]
            for frame in (raw[:-1], raw+b"x", b"X"+raw[1:]):
                with self.assertRaises(ValueError):
                    read_frame(BytesIO(frame), pin, len(raw), parent, True)
            item = run(folder/"f", parent, seed, "packet", pin, len(raw), BytesIO(raw*2), sink, "cpu", mini=True)
            actual = unpack(sink.getvalue(), item["sha256"], item)
            cases = training(panels(), True)
            order = batches(seed, "staged", 24576)
            net, opt = initialized(seed, True, "cpu", True)
            for bank, start in ((encode(cases, "cpu"), 0), (field_bank(cases), 12288)):
                for _, ids in order[start:start+2]:
                    update(net, opt, take(bank, torch.tensor(ids)), "route")
            self.assertEqual(actual["cursor"], 4)
            self.assertTrue(full_match(net.state_dict(), actual["net"]))
            self.assertTrue(full_match(opt.state_dict(), actual["opt"]))
            self.assertTrue(torch.equal(torch.get_rng_state(), actual["cpu"]))
