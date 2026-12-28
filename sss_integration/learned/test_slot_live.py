"""Synthetic tests of full-trace parity, treatment identity and group retention."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.ledger import put
from sss.suites.ascii_school.learned.slot_learning import LABEL
from .evaluate import evaluate
from .slot_learning import AttentionCounts
from .slot_live import STEPS, TRAINING, checkpoints, measure, receipts, run
from .test_position import positional
from .test_position_replay import toy
from .test_system import MockCall


class SlotLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.graphs, cls.tape = toy()
        cls.net = MockCall()
        cls.model = positional().requires_grad_(False)
        # Choose the returned register on the second decision, so the shift matters.
        with torch.no_grad():
            cls.model.head.bias[5] = 4
            cls.model.head.bias[4] = 5
            cls.model.head.weight[4:6].zero_()
            cls.model.cell.bias_ih[128] = 0
            cls.model.cell.weight_ih[128, -1] = 4
            cls.model.head.weight[5, 0] = 5
        seen = AttentionCounts()
        cls.saved = evaluate(cls.model, cls.tape, cls.graphs, "binary", observer=seen)
        cls.counts = seen.summary()

    def check(self, shifted, prior=None, counts=None):
        policy = self.model, self.saved if prior is None else prior, self.counts if counts is None else counts
        return measure(self.net, self.graphs, self.tape, policy, shifted, lambda: None)

    def test_free_and_shift_agree_with_their_own_offline_execution(self):
        native, a = self.check(False)
        changed, b = self.check(True)
        self.assertNotEqual(native["decisions"], changed["decisions"])
        self.assertEqual(native["ids"], changed["ids"])
        self.assertEqual(a.keys(), b.keys())
        self.assertEqual(native["online"]["calls"], 1152)
        self.assertEqual(changed["cached"]["calls"], 1152)

    def test_same_counts_different_event_rejected(self):
        row = deepcopy(self.saved)
        row["events"][0][0][5] ^= 1
        with self.assertRaisesRegex(ValueError, "events"):
            self.check(False, prior=row)

    def test_selector_count_drift_rejected(self):
        with self.assertRaisesRegex(ValueError, "assessment"):
            self.check(False, counts={})

    def test_bad_termination_or_shift_marker_rejected(self):
        for field in ("assisted", "shifted"):
            with self.assertRaises(ValueError):
                self.check(False, prior=dict(self.saved, **{field: True}))

    def test_guard_interrupts(self):
        with self.assertRaises(TimeoutError):
            measure(self.net, self.graphs, self.tape, (self.model, self.saved, self.counts), False,
                    lambda: (_ for _ in ()).throw(TimeoutError()))

    def test_missing_reading_or_wrong_panel(self):
        for graphs, models in ((self.graphs, dict.fromkeys(STEPS)), (self.graphs*24, {9216: None})):
            with self.assertRaises(ValueError):
                run(self.net, graphs, self.tape, models, lambda: None)
        with self.assertRaises(ValueError):
            checkpoints(None, {}, dict.fromkeys(STEPS), "confirm")

    def test_all_conditions_counted(self):
        def fake(net, graphs, tape, policy, shifted, guard):
            tape.lookups += 9
            row = dict(ids="same", online=dict(calls=9))
            groups = {k: {metric: {j: j < policy for j in range(4)}
                          for metric in ("original", "endpoint", "strict", "in_family")}
                      for k in ("AA", "AB", "BA", "BB")}
            return row, groups

        class Tape:
            lookups = 0

        with patch("sss_integration.learned.slot_live.retape", return_value=(Tape(), dict(calls=4608))), \
                patch("sss_integration.learned.slot_live.measure", side_effect=fake):
            out = run(None, self.graphs*24, None, {9216: 2, 12288: 3}, lambda: None)
        self.assertEqual(out["calls"], 4644)
        self.assertEqual(out["lookups"], 36)
        for name in ("unchanged", "shift"):
            self.assertEqual(out["retention"][name]["BA"]["strict"],
                             dict(kept=2, gained=1, lost=0, neither=1))


class ReceiptPair(unittest.TestCase):
    def make(self, root, change=None):
        self.record = {"experiment": LABEL, "seed": 7612}
        rid = digest(self.record)
        (root/rid).mkdir()
        self.pins = []
        for n, step in enumerate(STEPS):
            row = dict(identity=self.record, run_id=rid, code=TRAINING, status="COMPLETE",
                       step=step, requested_step=step, cursor=8*step, prior=dict(step=step-3072, sha256=str(n)*64),
                       sha256=str(n+1)*64, model="a"*64, observations="b"*64, folder=f"attempt-{step}-8")
            if change and n:
                row.update(change)
            self.pins.append(put(root/rid/f"step-{step}.json", row))

    def test_exact_pair(self):
        with TemporaryDirectory() as d:
            root = Path(d).resolve()
            self.make(root)
            self.assertEqual(tuple(receipts(root, self.record, self.pins)), STEPS)
            with self.assertRaises(ValueError):
                receipts(root, self.record, self.pins[::-1])

    def test_broken_pair_before_reading_weights(self):
        for change in (dict(prior=dict(step=9216, sha256="f"*64)), dict(code="0"*64),
                       dict(cursor=0), dict(status="RUNNING"), dict(folder="../another"),
                       dict(identity={"experiment": "E2"})):
            with self.subTest(change=change), TemporaryDirectory() as d:
                root = Path(d).resolve()
                self.make(root, change)
                with self.assertRaises(ValueError):
                    receipts(root, self.record, self.pins)
