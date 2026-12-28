from collections import Counter
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from .dnpa_regularization import full_match
from .reader_ba_long import unpack
from .reader_substeps import run as value
from .reader_substeps_compare import (
    OMIT, compose, encode, field_bank, initialized, panels, read_report, run, single, stream_plan, take, training, validate,
)
from .reader_substeps_fields import run as fields
from .reader_substeps_lag import run as lag


class Comparison(unittest.TestCase):
    def test_real_exposure(self):
        for schedule, counts in (("staged", (12288, 12288, 24576)), ("direct", (0, 0, 49152)),
                                 ("interleaved", (12288, 12288, 24576))):
            plan = stream_plan(7612, schedule, 49152, False)
            self.assertEqual(Counter(t for t, _ in plan), Counter(dict(zip("VFC", counts))))
            self.assertEqual(plan[:36864], stream_plan(7612, schedule, 36864, False))
            self.assertTrue(all(len(batch) == 8 for _, batch in plan))
        self.assertEqual(OMIT, (1, 0))

    def test_unequal_task_and_stream_rejected(self):
        with TemporaryDirectory() as root, BytesIO() as sink:
            for schedule, end in (("staged", 12288), ("direct", 24576), ("interleaved", 36864)):
                with self.assertRaisesRegex(ValueError, "Invalid comparison"):
                    run(Path(root)/"bad", 7612, "packet", schedule, end, sink, "cpu", mini=True)

    def test_extension_guards(self):
        for arch, schedule, end in (("sequence", "staged", 61440), ("packet", "direct", 61440),
                                    ("packet", "staged", 49152)):
            with self.assertRaisesRegex(ValueError, "Unregistered extension"):
                run(None, 7612, arch, schedule, end, None, "cpu", incoming=(), extension=True)
        for end in (61440, 73728, 86016, 98304):
            with self.assertRaisesRegex(ValueError, "49152 anchor"):
                run(None, 7612, "packet", "staged", end, None, "cpu", extension=True,
                    incoming=({"design": {"parent": "wrong"}}, "wrong", 1, None))
            with self.assertRaisesRegex(ValueError, "Invalid comparison"):
                run(None, 7612, "packet", "staged", end, None, "cpu")

    def check_chain(self, arch, schedule, *, follow_up=False, longer=False):
        seed = 7612
        with TemporaryDirectory() as root:
            path = Path(root)
            incoming = None
            if schedule == "staged":
                with BytesIO() as first, BytesIO() as second:
                    v = value(path/"v", seed, arch, first, "cpu", mini=True)
                    data = first.getvalue()
                    f = fields(path/"f", v, seed, arch, v["sha256"], len(data),
                               BytesIO(data*2), second, "cpu", mini=True)
                    data = second.getvalue()
                    incoming = f, f["sha256"], len(data), BytesIO(data*2)
                ends = (36864, 49152, 61440, 73728, 86016, 98304) if arch == "packet" else (36864, 49152)
                if follow_up:
                    from sss.suites.ascii_school.reader_substeps_lag import BLOCKS
                    ends += BLOCKS
                    if longer:
                        from sss.suites.ascii_school.reader_substeps_longer import BLOCKS as MORE
                        from .reader_substeps_longer import run as continue_lag
                        ends += MORE
            else:
                ends = (12288, 24576)
            history = []
            for end in ends:
                with BytesIO() as sink:
                    if end > 98304:
                        runner = continue_lag if longer and end > 147456 else lag
                        result = runner(path/str(end), seed, end, sink, "cpu", incoming, mini=True)
                        self.assertEqual(result["design"]["lag_parents"], history)
                    else:
                        result = run(path/str(end), seed, arch, schedule, end, sink, "cpu", incoming=incoming,
                                     mini=True, extension=end > 49152)
                    if end >= 98304:
                        history.append(result["sha256"])
                    data = sink.getvalue()
                self.assertEqual(read_report(path/str(end)), result)
                current = unpack(data, result["sha256"], result)
                if end <= 49152:
                    plan = stream_plan(seed, schedule, end, True)
                else:
                    direct = stream_plan(seed, "direct", 49152, False)
                    plan = stream_plan(seed, schedule, 24576, True)+direct[:4*(end//12288-2)]
                self.assertEqual(current["cursor"], len(plan))
                self.assertEqual({k: v["count"] for k, v in result["rows"][-1]["interval"].items()},
                                 Counter(t for t, _ in plan[-4:]))
                if incoming:
                    self.assertEqual(result["design"]["boundary"], incoming[0]["rows"][-1]["model"])
                    for key in ("order", "fields", "schedule", "initial"):
                        wrong = deepcopy(incoming[0])
                        wrong["design"][key] = "wrong"
                        with self.assertRaisesRegex(ValueError, "Changed parent"):
                            validate(wrong, result["design"], len(plan)-4, plan)
                incoming = result, result["sha256"], len(data), BytesIO(data*2)

            # Compare against uninterrupted native updates without recomputation.
            data = panels()
            one = training(data, True)
            banks = dict(V=encode(one, "cpu"), F=field_bank(one), C=encode(training(data, False, OMIT), "cpu"))
            net, opt = initialized(seed, arch == "packet", "cpu", True)
            for task, ids in plan:
                batch = take(banks[task], torch.tensor(ids))
                if task == "C":
                    compose(net, opt, batch, "both")
                else:
                    single(net, opt, batch, "route")
            self.assertTrue(full_match(net.state_dict(), current["net"]))
            self.assertTrue(full_match(opt.state_dict(), current["opt"]))
            self.assertTrue(torch.equal(torch.get_rng_state(), current["cpu"]))

    def test_longer_chain_against_uninterrupted_updates(self):
        self.check_chain("packet", "staged", follow_up=True, longer=True)

    def test_lag_chain_against_uninterrupted_updates(self):
        self.check_chain("packet", "staged", follow_up=True)

    def test_staged_switch_and_second_segment(self):
        self.check_chain("packet", "staged")

    def test_sequence_staged_switch_and_second_segment(self):
        self.check_chain("sequence", "staged")

    def test_direct_no_reset(self):
        self.check_chain("sequence", "direct")

    def test_interleaving_keeps_three_orders(self):
        self.check_chain("sequence", "interleaved")

    def test_changed_reading_invalidates_manifest(self):
        import json
        from sss.records import digest
        from .reader_substeps_compare import write_row

        with TemporaryDirectory() as root:
            folder = Path(root)
            row = dict(step=96, model="original")
            manifest = dict(design=dict(steps=[96]), row_digests=[digest(row)])
            (folder/"run.json").write_text(json.dumps(manifest))
            write_row(folder, dict(row, model="changed"))
            with self.assertRaisesRegex(ValueError, "Changed reading"):
                read_report(folder)
            with self.assertRaises(FileExistsError):
                write_row(folder, row)
