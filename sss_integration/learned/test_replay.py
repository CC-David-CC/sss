"""Tiny synthetic CPU controls, never a source of scientific measurements."""

from copy import deepcopy
from io import BytesIO
import unittest

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import probes, edit_scores
from sss.suites.ascii_school.reader_substeps import panels

from ..dnpa_probe import identity
from ..reader_substeps import initialized
from ..reader_substeps_eval import prepare_tests, probe
from ..reader_substeps_fields import read_frame
from .replay import (capture, checked_index, identity_of, paired_edits, source_digest,
                     verify_bank, verify_frozen)


class HistoricalControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.use_deterministic_algorithms(True)
        cls.bank = panels()

    def test_pins(self):
        ids = set()
        for index in range(21):
            row, design = checked_index(index)
            ids.add(digest(identity_of(row)))
            if index == 0:
                with self.assertRaisesRegex(ValueError, "Wrong bank"):
                    verify_bank(dict(design, practice="0"*64), self.bank)
            splits = verify_bank(design, self.bank)
            print(index, digest(identity_of(row)), row["checkpoint"], row["size"], digest(design))
        self.assertEqual(len(ids), 21)
        print("splits", splits, "source", source_digest())

    def test_bad_parent(self):
        with self.assertRaisesRegex(ValueError, "Changed parent"):
            read_frame(BytesIO(b"untrusted"), "a"*64, 9, {"sha256": "b"*64}, False)

    def test_native_capture(self):
        data = {k: p[:2] for k, p in self.bank.items()}
        net, _ = initialized(7612, True, "cpu", True)
        pin, rng = identity(net), (torch.get_rng_state(), None)
        net.eval().requires_grad_(False)
        expected = probe(net, prepare_tests(data), "cpu", True)
        result = capture(net, data, "cpu", expected)
        self.assertEqual(len(result["fresh"]["native"]), 2)
        expected2 = deepcopy(expected)
        expected2["validation"]["native"]["calls"] += 1
        with self.assertRaisesRegex(ValueError, "REPLAY_MISMATCH"):
            capture(net, data, "cpu", expected2)
        cases, _ = probes(5)
        outputs = paired_edits(net, "cpu", cases)
        self.assertEqual(sum(z["n"] for z in edit_scores(cases, outputs).values()), len(cases))
        verify_frozen(net, pin, rng, "cpu")
