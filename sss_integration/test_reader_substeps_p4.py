from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import batches, panels
from .dnpa_regularization import full_match
from .reader_address import run as original, update
from .reader_ba_long import unpack
from .reader_compose import encode, take
from .reader_substeps import initialized
from .reader_substeps_fields import field_bank
from .reader_substeps_p4 import run
from .reader_substeps_readback import validate_checkpoint


class P4Resume(unittest.TestCase):
    def test_exact_continuation_from_address(self):
        seed = 7612
        with TemporaryDirectory() as root, BytesIO() as archive, BytesIO() as result:
            out = Path(root)
            parent = original(out/"original", "packet_route", seed, "cpu", True, archive)
            archive.seek(0)
            item = run(out/"resume", seed, 2, parent, archive, result, "cpu", mini=True)
            validate_checkpoint(result.getvalue(), item, mini=True)
            with self.assertRaisesRegex(ValueError, "Bad digest"):
                validate_checkpoint(result.getvalue()[:-1], item, mini=True)
            state = unpack(result.getvalue(), item["sha256"], item)
            bank = encode(training(panels(), True), "cpu")
            net, opt = initialized(seed, True, "cpu", True)
            for _, ids in batches(seed, "staged", 12288)[:5]:
                update(net, opt, take(bank, torch.tensor(ids)), "route")
            self.assertTrue(full_match(net.state_dict(), state["net"]))
            self.assertTrue(full_match(opt.state_dict(), state["opt"]))
            self.assertTrue(torch.equal(torch.get_rng_state(), state["cpu"]))
            reference_rng = torch.get_rng_state()
            with BytesIO() as following:
                result.seek(0)
                entry = run(out/"field", seed, 5, item, result, following, "cpu", mini=True)
                validate_checkpoint(following.getvalue(), entry, mini=True)
                restored = unpack(following.getvalue(), entry["sha256"], entry)
            # The independent CPU validator constructs a fresh model. Continue
            # the native reference from its own step-five RNG.
            torch.set_rng_state(reference_rng)
            mixed = field_bank(training(panels(), True))
            for _, ids in batches(seed, "staged", 24576)[12288:12290]:
                update(net, opt, take(mixed, torch.tensor(ids)), "route")
            self.assertEqual(entry["design"]["anchor"], item["sha256"])
            self.assertEqual(entry["rows"][-1]["step"], 7)
            self.assertTrue(full_match(net.state_dict(), restored["net"]))
            self.assertTrue(full_match(opt.state_dict(), restored["opt"]))
            self.assertTrue(torch.equal(torch.get_rng_state(), restored["cpu"]))
            parent["design"]["order"] = "wrong"
            with self.assertRaisesRegex(ValueError, "address order"):
                run(out/"bad", seed, 2, parent, archive, result, "cpu", mini=True)
