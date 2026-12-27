"""Order receipt fixtures. No fixture is a new intervention outcome."""

from copy import deepcopy
import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import batches
from sss.suites.ascii_school.reader_substeps_extension import PARENTS
from sss.suites.ascii_school.reader_substeps_order import block_plan
from tools.residual.reader_substeps_fields import ROOT
from tools.residual.reader_substeps_phase import REFERENCE_MODELS, SIZES, check_design, check_initial, strip_hits, verify


def reference():
    return dict(seed=7612, stream=7612, phase=0, step=49152, checkpoint=PARENTS[7612],
                panels=json.loads((ROOT/"fields-7612-packet-staged.json").read_bytes())["design"]["panels"],
                order=digest(batches(7612, "staged", 49152)), model=REFERENCE_MODELS[7612], native="a"*64, rng=["1"*64, "2"*64])


class PhaseReceipts(unittest.TestCase):
    def test_empty_loop_clock_keeps_bounded_overhead(self):
        row = dict(step=0, model="initial", interval={}, train_s=4.639150574803352e-6,
                   elapsed=27.04, probe_s=7.46)
        run = dict(restore_s=0, boundary_s=0, setup_s=15, split_s=4.57,
                   design=dict(initial="initial"), rows=[row])
        check_initial(run)
        check_initial(dict(run, rows=[dict(row, train_s=0)]))
        for patch in (dict(step=1), dict(model="later"), dict(interval={"V": {"count": 1}}),
                      dict(train_s=-1e-6), dict(train_s=.02), dict(train_s=float("nan"))):
            with self.subTest(patch), self.assertRaisesRegex(ValueError, "fresh start"):
                check_initial(dict(run, rows=[dict(row, **patch)]))

    @classmethod
    def setUpClass(cls):
        cls.ref = reference()
        cls.prior = json.loads((ROOT/"fields-7612-packet-staged.json").read_bytes())
        # Reuse only the shape and scoring identities of a known full-size block.
        cls.sample = json.loads((ROOT/"compare-7612-packet-staged-36864.json").read_bytes())
        block = [7612, 7612, 1, 36864]
        cls.sample["design"].update(schedule="order", block=block, stream=7612, phase=1, task="C",
                                 rng=cls.ref["rng"], order=digest(block_plan(*block)))
        cls.sample["archive"]["run_sha256"] = "6"*64

    def test_original_model_and_checkpoint_pairs(self):
        from tools.residual.reader_substeps_trajectories import history

        for stream, checkpoint in PARENTS.items():
            block = history(stream, "packet", "staged")[-1]
            self.assertEqual(block["sha256"], checkpoint)
            self.assertEqual(block["rows"][-1]["model"], REFERENCE_MODELS[stream])

    def test_three_distinct_phase_constraints(self):
        verify(self.sample, self.prior, self.ref)
        for patch in (dict(phase=2), dict(order=digest(batches(7612, "staged", 36864))),
                      dict(rng=["2"*64, "1"*64]), dict(parent="e"*64)):
            with self.subTest(key=list(patch)), self.assertRaises(ValueError):
                check_design(dict(self.sample["design"], **patch), self.prior, self.ref)
        for patch in (dict(checkpoint=PARENTS[7613]), dict(stream=7614), dict(order="a"*64), dict(model="0"*64)):
            with self.assertRaisesRegex(ValueError, "replay reference"):
                check_design(self.sample["design"], self.prior, dict(self.ref, **patch))

    def test_common_stream_uses_its_own_initial_weights(self):
        from sss.suites.ascii_school.reader_substeps_order import INITIAL
        from sss.suites.ascii_school.reader_substeps import READINGS

        block = [7613, 7612, 0, 12288]
        cfg = dict(self.sample["design"], block=block, seed=7613, phase=0, start=0,
                   steps=[s for s in READINGS if s <= 12288], initial=INITIAL[7613], task="V",
                   order=digest(block_plan(*block)), restart=dict(step=2, split=1, model="a"*64))
        del cfg["parent"], cfg["boundary"]
        check_design(cfg, None, self.ref)
        with self.assertRaises(ValueError):
            check_design(dict(cfg, initial=INITIAL[7612]), None, self.ref)
        with self.assertRaises(ValueError):
            check_design(cfg, self.prior, self.ref)

    def test_strip_only_aligned_hits(self):
        panels, originals = {}, {}
        for name, n in SIZES.items():
            flags = {k: [1, 0]+[0]*(width-2) for k, width in (("familiar", 3*n//2), ("omitted", n//2))}
            originals[name] = flags
            panels[name] = dict(native=dict(cells={
                k: dict(groups=v[:], stages=[dict(exact=1)]) for k, v in flags.items()}))
        row = dict(scores=panels, originals=originals)
        bad = deepcopy(row)
        bad["originals"]["fresh"]["familiar"][:2] = [0, 1]
        with self.assertRaisesRegex(ValueError, "original hits"):
            strip_hits(bad)
        strip_hits(row)
        self.assertNotIn("originals", row)
        self.assertEqual(row["originals_sha256"], digest(originals))

    def test_reject_private_flags_and_missing_step(self):
        for key in ("groups", "originals", "outputs", "hits"):
            with self.assertRaisesRegex(ValueError, "Private data"):
                verify(dict(self.sample, **{key: [1, 0]}), self.prior, self.ref)
        with self.assertRaises(ValueError):
            verify(dict(self.sample, rows=self.sample["rows"][:-1]), self.prior, self.ref)
