from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ba_long import indices
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_ordered import FOLDS
from .dnpa_regularization import full_match
from .reader_ba_long import restore, run, unpack
from .reader_compose import Composer, encode, take
from .reader_ordered import run as original, update
from .structured_delayed import optimizer


class Continuation(unittest.TestCase):
    def test_split_against_five_updates(self):
        seed = 7612
        bank = encode(training(tables(), False, FOLDS["BA"]), "cpu")
        for cell in ("packet_both", "sequence_shift"):
            with self.subTest(cell=cell), TemporaryDirectory() as tmp:
                root = Path(tmp)
                raw, saved = BytesIO(), BytesIO()
                parent = original(root/"old", cell, seed, "BA", "cpu", True, raw)
                raw.seek(0)
                result = run(root/"new", parent, seed, cell, 2, raw, saved, "cpu", mini=True)
                pin = result["sha256"]
                actual = unpack(saved.getvalue(), pin, result)
                torch.manual_seed(seed)
                net = Composer(cell.startswith("packet"), 32, 64, 4, 8)
                opt = optimizer(net)
                for batch in torch.tensor(indices(seed, 2304)[:40]).view(-1, 8):
                    update(net, opt, take(bank, batch), cell.split("_")[1])
                self.assertTrue(full_match(net.state_dict(), actual["net"]))
                self.assertTrue(full_match(opt.state_dict(), actual["opt"]))
                self.assertTrue(torch.equal(torch.get_rng_state(), actual["cpu"]))
                with self.assertRaisesRegex(ValueError, "digest"):
                    unpack(saved.getvalue()[:-1], pin, result)
                actual["opt"]["param_groups"][0]["lr"] *= 2
                with self.assertRaisesRegex(ValueError, "AdamW"):
                    restore(net, opt, actual, "cpu")
                parent["design"]["order"] = "wrong"
                with self.assertRaisesRegex(ValueError, "drift"):
                    run(root/"bad", parent, seed, cell, 2, raw, saved, "cpu", mini=True)
