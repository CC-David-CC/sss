"""Fork fixed and changing presentations from the same miniature optimizer."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from sss.suites.ascii_school.reader_substeps_longer_pins import CHAINS, MODELS
from sss.suites.ascii_school.reader_substeps_row_order import ENDS, FORK, STEP
from sss.suites.ascii_school.reader_substeps_row_recovery import BLOCKS, manifest, window
from .dnpa_regularization import full_match
from .reader_ba_long import restore, unpack
from .reader_substeps import run as value
from .reader_substeps_compare import advance, initialized, read_report, run as compose
from .reader_substeps_fields import run as fields
from .reader_substeps_lag import run as lag
from .reader_substeps_longer import run as original
from .reader_substeps_row_order import batch
from .reader_substeps_row_train import history, run


def incoming(record, data):
    return record, record["sha256"], len(data), BytesIO(data*2)


def fork(root, seed):
    with BytesIO() as one, BytesIO() as two:
        v = value(root/"v", seed, "packet", one, "cpu", mini=True)
        data = one.getvalue()
        parent = fields(root/"f", v, seed, "packet", v["sha256"], len(data),
                        BytesIO(data*2), two, "cpu", mini=True)
        data = two.getvalue()
    for end in range(36864, FORK+1, STEP):
        source = incoming(parent, data)
        with BytesIO() as sink:
            folder = root/str(end)
            if end <= 98304:
                parent = compose(folder, seed, "packet", "staged", end, sink, "cpu",
                                 incoming=source, mini=True, extension=end > 49152)
            else:
                parent = lag(folder, seed, end, sink, "cpu", source, mini=True)
            data = sink.getvalue()
    return parent, data


class Presentation(unittest.TestCase):
    def test_real_parent_pins(self):
        for seed, pins in CHAINS.items():
            design = dict(seed=seed, arch="packet", schedule="staged", start=FORK-STEP,
                          parent=pins[-2], lag_parents=list(pins[:-1]), mini=False)
            parent = dict(design=design, rows=[dict(step=FORK, model=MODELS[seed][-1])], sha256=pins[-1])
            for arm in ("fixed", "varying"):
                self.assertEqual(history(seed, arm, ENDS[0], parent, pins[-1], False), list(pins))
            with self.assertRaises(ValueError):
                history(seed, "original", ENDS[0], parent, pins[-1], False)
            with self.assertRaises(ValueError):
                history(seed, "fixed", ENDS[0], parent, "0"*64, False)

    def test_matched_fork_and_serial_restarts(self):
        seed = 7612
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            start, payload = fork(root, seed)
            chains = {}
            for arm in ("fixed", "varying"):
                parent, data = start, payload
                readings = []
                for end in BLOCKS:
                    folder = root/f"{arm}-{end}"
                    with BytesIO() as sink:
                        parent = run(folder, seed, end, sink, "cpu", incoming(parent, data),
                                     arm=arm, mini=True)
                        data = sink.getvalue()
                    self.assertEqual(read_report(folder), parent)
                    self.assertEqual(parent["design"]["presentation"], manifest(seed, arm, end))
                    readings.append(parent["rows"][-1]["model"])
                    if end == ENDS[0]:
                        other = "fixed" if arm == "varying" else "varying"
                        with self.assertRaisesRegex(ValueError, "row-order parent"):
                            history(seed, other, ENDS[1], parent, parent["sha256"], True)
                        with self.assertRaisesRegex(ValueError, "Cannot resume"):
                            original(root/"invalid", seed, ENDS[1], BytesIO(), "cpu",
                                     incoming(parent, data), mini=True)
                # Uninterrupted native updates with every mini-block's exact absolute cursor.
                target = unpack(data, parent["sha256"], parent)
                net, opt = initialized(seed, True, "cpu", True)
                restore(net, opt, unpack(payload, start["sha256"], start), "cpu")
                for end in BLOCKS:
                    for cursor in range(end-STEP, end-STEP+4):
                        raw = ("C", window(end).indices(seed, cursor))
                        advance(net, opt, batch(seed, arm, cursor, raw, "cpu"), recompute=False)
                self.assertTrue(full_match(net.state_dict(), target["net"]))
                self.assertTrue(full_match(opt.state_dict(), target["opt"]))
                self.assertTrue(torch.equal(torch.get_rng_state(), target["cpu"]))
                chains[arm] = readings
            self.assertEqual(chains["fixed"][0], chains["varying"][0])
            self.assertNotEqual(chains["fixed"][1], chains["varying"][1])
