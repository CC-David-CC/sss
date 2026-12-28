from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from .dnpa_regularization import full_match
from .reader_ba_long import unpack
from .reader_substeps_order_retention import layout as extension_layout, run as extend
from .reader_substeps import run as value
from .reader_substeps_fields import run as fields
from .reader_substeps_order_train import (
    OMIT, advance, encode, field_bank, layout, panels, read_report, run, start, take, training, validate,
)


class OrderTraining(unittest.TestCase):
    def check(self, seed, stream, phase):
        data = panels()
        one = training(data, True)
        banks = dict(V=encode(one, "cpu"), F=field_bank(one), C=encode(training(data, False, OMIT), "cpu"))
        first = (seed, stream, 0, 12288) if seed != stream else (seed, stream, phase, 36864)
        ref, opt, origin = start(first, "cpu", mini=True)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            cursor = 0
            prior = None
            if seed == stream:
                with BytesIO() as v, BytesIO() as f:
                    old = value(root/"v", seed, "packet", v, "cpu", mini=True)
                    raw = v.getvalue()
                    prior = fields(root/"f", old, seed, "packet", old["sha256"], len(raw),
                                   BytesIO(raw*2), f, "cpu", mini=True)
                    raw = f.getvalue()
            ends = (36864, 49152) if prior else (12288, 24576, 36864, 49152)
            for end in ends+(61440, 73728):
                block = seed, stream, phase if end > 24576 else 0, end
                continued = end > 49152
                plan, offset, _ = (extension_layout if continued else layout)(block, True)
                incoming = (prior, prior["sha256"], len(raw), BytesIO(raw*2)) if prior else None
                with BytesIO() as sink:
                    folder = root/str(end)
                    execute = extend if continued else run
                    result = execute(folder, block, sink, "cpu", mini=True, incoming=incoming)
                    self.assertEqual(read_report(folder), result)
                    raw = sink.getvalue()
                d = result["design"]
                self.assertEqual(tuple(d["rng"]), origin["rng"])
                if prior:
                    self.assertEqual(d["boundary"], prior["rows"][-1]["model"])
                    bad = deepcopy(prior)
                    if seed != stream or end == 49152:
                        bad["design"]["block"][2] += 1
                    else:
                        bad["design"]["order"] = "wrong"
                    with self.assertRaisesRegex(ValueError, "Different"):
                        if continued:
                            extend(folder, block, None, "cpu", mini=True,
                                   incoming=(bad, prior["sha256"], len(raw), None))
                        else:
                            validate(block, bad, prior["sha256"], d, plan[:offset])
                current = unpack(raw, result["sha256"], result)
                for task, ids in plan[cursor:]:
                    advance(ref, opt, (task, take(banks[task], torch.tensor(ids))), recompute=False)
                cursor = len(plan)
                self.assertEqual(current["cursor"], cursor)
                self.assertTrue(full_match(ref.state_dict(), current["net"]))
                self.assertTrue(full_match(opt.state_dict(), current["opt"]))
                self.assertTrue(torch.equal(current["cpu"], torch.get_rng_state()))
                row = result["rows"][-1]
                self.assertEqual("originals" in row, end == 49152)
                if end == 49152:
                    for name, mask in row["originals"]["fresh"].items():
                        cell = row["scores"]["fresh"]["native"]["cells"][name]
                        self.assertEqual(sum(mask), cell["stages"][-1]["exact"])
                prior = result

    def test_shared_prefix_and_rotated_windows(self):
        self.check(7613, 7612, 2)

    def test_historical_field_parent(self):
        self.check(7614, 7614, 1)

    def test_registered_continuation_only(self):
        with self.assertRaises(ValueError):
            layout((7613, 7612, 0, 61440), False)
        with self.assertRaises(ValueError):
            extension_layout((7613, 7613, 0, 61440), False)
        _, offset, steps = extension_layout((7614, 7612, 2, 73728), False)
        self.assertEqual(offset, 61440)
        self.assertEqual(steps, [64512, 67584, 70656, 73728])

    def test_reject_missing_or_unexpected_parent(self):
        for block, incoming in (((7612, 7612, 2, 36864), None), ((7613, 7612, 0, 12288), ())):
            with self.assertRaisesRegex(ValueError, "Wrong parent presence"):
                run(None, block, None, "cpu", incoming=incoming, mini=True)
