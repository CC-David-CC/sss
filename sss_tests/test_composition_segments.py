"""E6 equal exposure, checkpoint lineage and measured-cost requirements."""

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import unittest

from sss.records import digest
from sss.suites.ascii_school.learned.segments import (
    END, SHARED, STRIDE, TWIN, admitted_cost, identify, lattice, parent_at, protocol, segment,
)
from sss.suites.ascii_school.learned.sizes import footprint


def receipt(controls, streams, arm, end, ancestor=None):
    identity, part = identify(controls, streams, arm, end, ancestor)
    return dict(identity=identity, run_id=digest(identity), segment=part,
                step=end, optimizer_step=end, checkpoint=digest([arm, end]),
                model=digest([arm, end, "weights"]), initial="0"*64, status="COMPLETE")


def sample(controls):
    cfg = {k: controls[k] for k in ("code", "reader_seed", "torch", "geometry", "batch",
                                    "bank", "recompute")}
    cfg.update(version="pilot-only-v1", pilot=True, continuation_parent=False, device="cuda",
               measured=8, warmup=2)
    return dict(control=cfg, seed=7612, device="simulated", observations_for_quality=0,
                timed_updates=24, updates=30, split_test_updates=3,
                training={t: dict(updates=8, seconds=2, seconds_per_update=[.25]*8) for t in "VFC"},
                status="VERIFIED", size="3M", geometry=cfg["geometry"],
                initial="a"*64, reader="b"*64, receipt="c"*64, peak_B=50_000_000,
                save_B=37_000_000, peak_reserved_B=68_000_000, host_peak_B=170_000_000)


class ReaderHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parents = Path(__file__).resolve().parents[1]/"docs/residual/learned-composition/parents.json"
        cls.controls, cls.streams = protocol(json.loads(parents.read_bytes()), "3M", 7612, "d"*64,
                                             "fixture", "simulated", True)

    def test_cost_in_physical_units(self):
        groups = lattice()
        self.assertEqual(len(groups), 40)
        self.assertEqual(Counter(arm for arm, stop in groups),
                         {SHARED: 8, "direct": 16, "p4_fields": 8, "staged": 8})
        seen = set()
        for key in groups:
            self.assertTrue(parent_at(*key) in seen or parent_at(*key) is None)
            seen.add(key)
        self.assertEqual(len(seen)*STRIDE, 122880)
        self.assertEqual(json.loads(json.dumps(self.controls)), self.controls)

    def test_shared_is_single_parent(self):
        state = None
        for n in range(STRIDE, TWIN+1, STRIDE):
            state = receipt(self.controls, self.streams, SHARED, n, state)
        branches = [receipt(self.controls, self.streams, arm, TWIN+STRIDE, state)
                    for arm in ("staged", "p4_fields")]
        self.assertEqual([b["segment"]["task"] for b in branches], ["C", "F"])
        self.assertEqual(branches[0]["identity"]["parent"], branches[1]["identity"]["parent"])
        self.assertNotEqual(branches[0]["run_id"], branches[1]["run_id"])
        self.assertTrue(all(b["segment"]["examples"] == 24576 for b in branches))
        for branch in branches:
            self.assertEqual(branch["segment"]["prefix"], state["segment"]["order"])
        with self.assertRaises(ValueError):
            identify(self.controls, self.streams, "direct", TWIN+STRIDE, state)

    def test_no_extensions_and_no_ambiguous_prefix(self):
        for spec in [("p4_fields", TWIN), ("staged", TWIN), ("direct", END+STRIDE),
                     (SHARED, TWIN+STRIDE), ("direct", 3), ("direct", 0), ("unknown", STRIDE)]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                parent_at(*spec)

    def test_reject_slot_cursor_or_runtime_substitution(self):
        state = receipt(self.controls, self.streams, "direct", STRIDE)
        for key, value in (("status", "PILOT"), ("model", None), ("step", 0),
                           ("optimizer_step", 1), ("checkpoint", "missing"), ("run_id", "f"*64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                identify(self.controls, self.streams, "direct", 2*STRIDE, dict(state, **{key: value}))
        bad = dict(state, identity=dict(state["identity"], seed=7613))
        bad["run_id"] = digest(bad["identity"])
        with self.assertRaises(ValueError):
            identify(self.controls, self.streams, "direct", 2*STRIDE, bad)
        with self.assertRaises(ValueError):
            identify(dict(self.controls, torch="other"), self.streams, "direct", 2*STRIDE, state)

    def test_stream_is_never_chosen_from_results(self):
        altered = self.streams["direct"].copy()
        altered[0], altered[1] = altered[1], altered[0]
        with self.assertRaisesRegex(ValueError, "order changed"):
            segment(self.controls, dict(self.streams, direct=altered), "direct", STRIDE)
        with self.assertRaisesRegex(ValueError, "No pilot"):
            identify(dict(self.controls, pilot=True), self.streams, "direct", STRIDE)

    def test_equal_cost_units(self):
        out = admitted_cost(sample(self.controls), self.controls)
        self.assertEqual(out["train_only_seconds_per_seed"], .25*122880)
        self.assertEqual(out["retained_at_pilot_size_B"], 40*37_000_000)
        self.assertEqual(out["retained_payload_floor_B"], 40*footprint("3M")["adam_payload_B"])
        self.assertIn("evaluations", out["excludes"])

    def test_cost_requires_device_and_all_samples(self):
        raw = sample(self.controls)
        for field, v in (("device", "different"), ("peak_B", 1), ("save_B", 0),
                         ("observations_for_quality", 1), ("reader", raw["initial"])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                admitted_cost(dict(raw, **{field: v}), self.controls)
        other = deepcopy(raw)
        other["training"]["F"]["seconds_per_update"][3] = float("nan")
        with self.assertRaisesRegex(ValueError, "timing sample"):
            admitted_cost(other, self.controls)
