"""Tiny task controls for the live E2 comparison. No trained weights or accelerator."""

from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

import torch

from .evaluate import evaluate
from .position_live import (BUNDLES, STEPS, SETTINGS, check_aggregate, live_pair, retape,
                            run, selection, tasks, ONLINE, PLAN)
from .position_replay import one
from .test_position import positional
from .test_position_replay import toy
from .test_system import MockCall


def aggregate(row):
    return dict(lookups=row["cost"]["calls"], requests=len(row["events"]),
                orders={o: dict(groups=24, original=r["original"], endpoint=r["endpoint"],
                                strict=r["strict"], in_family=r["in_family"], first=r["survived_1"])
                        for o in ("AA", "AB", "BA", "BB") for r in [row["scores"][o]]})


class OnlinePosition(TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.graphs, cls.fixed = toy()
        cls.policies = {t: positional() for t in STEPS}
        cls.net = MockCall()
        cls.ref = aggregate(evaluate(None, cls.fixed, cls.graphs, "binary"))
        cls.ctrl = {m: aggregate(one(cls.policies[9216], cls.fixed, cls.graphs, m)) for m in SETTINGS}

    def test_fixed_layout(self):
        slots = [entry for a in BUNDLES for entry in tasks(a)]
        self.assertEqual(len(slots), 15)
        self.assertEqual(set(slots), {("supplied", 0)} | {(m, s) for s in STEPS for m in SETTINGS})
        for bundle in BUNDLES:
            self.assertEqual(len(tasks(bundle)), 5)
        self.assertIn(("reverse", 9216), tasks("partial"))
        self.assertIn(("reverse", 12288), tasks("contrast"))
        with self.assertRaises(ValueError):
            tasks("pick-best")

    def test_device_census(self):
        calls = []
        fresh, data = retape(self.net, self.graphs, self.fixed, lambda: calls.append(1))
        self.assertGreaterEqual(len(calls), 2)
        self.assertEqual(data["calls"], 192)
        self.assertTrue(torch.equal(fresh.tokens, self.fixed.tokens))
        self.assertNotEqual(fresh.tokens.data_ptr(), self.fixed.tokens.data_ptr())
        fresh.tokens[0, 0, 0, 0, 0, 0, 1] = -1
        with self.assertRaisesRegex(ValueError, "Device does not match"):
            retape(self.net, self.graphs, fresh, lambda: None)

    def test_all_conditions(self):
        for bundle in BUNDLES:
            for mode, step in tasks(bundle):
                with self.subTest(mode=mode, step=step):
                    expected = self.ctrl[mode] if step else self.ref
                    pair = live_pair(self.net, self.fixed, self.graphs, self.policies, mode, step,
                                     lambda: None, expected)
                    # This toy uses position two to read an earlier result. In reverse
                    # there is no such result yet. The attempted action makes no call.
                    count = 0 if mode == "reverse" else 1152
                    self.assertEqual(expected["requests"], 576)
                    self.assertEqual(expected["lookups"], count)
                    self.assertEqual(pair["calls"], count)
                    self.assertEqual(pair["lookups"], count)
                    if mode == "reverse":
                        self.assertEqual(sum(r["original"] for r in pair["scores"].values()), 0)
                    self.assertEqual(pair["scores"], expected["orders"])
                    self.assertIsNot(pair["scores"], expected["orders"])
                    self.assertEqual(pair["online"]["method"], "online")
                    if mode == "both_shift":
                        self.assertEqual(sum(a["original"] for a in pair["scores"].values()), 0)

    def test_must_check_events(self):
        from . import position_live
        evaluate_one = position_live.one
        def drift(model, reader, *args, **kwargs):
            row = evaluate_one(model, reader, *args, **kwargs)
            if reader is self.fixed:
                row["events"][0][0][5] ^= 1
            return row
        with patch.object(position_live, "one", drift), self.assertRaisesRegex(ValueError, "events"):
            live_pair(self.net, self.fixed, self.graphs, self.policies, "both", 9216, lambda: None,
                      self.ctrl["both"])

    def test_failure_is_visible(self):
        def refuse():
            raise RuntimeError("allocation expired")
        with self.assertRaisesRegex(RuntimeError, "allocation expired"):
            retape(self.net, self.graphs, self.fixed, refuse)
        with self.assertRaisesRegex(RuntimeError, "allocation expired"):
            live_pair(self.net, self.fixed, self.graphs, self.policies, "native", 9216, refuse, {})
        for bad, step in (("native", 0), ("supplied", 9216), ("force", 12288)):
            with self.assertRaises(ValueError):
                live_pair(self.net, self.fixed, self.graphs, self.policies, bad, step, lambda: None, {})
        with self.assertRaises(ValueError):
            run("reference", self.net, self.graphs, self.fixed, self.policies, {}, lambda: None)

    def test_bad_reference(self):
        row = evaluate(None, self.fixed, self.graphs, "binary")
        changed = deepcopy(self.ref)
        changed["orders"]["BA"]["strict"] -= 1
        with self.assertRaisesRegex(ValueError, "Changed BA"):
            check_aggregate(row, changed)
        with self.assertRaisesRegex(ValueError, "call count"):
            check_aggregate(row, dict(self.ref, lookups=0))

    def test_immutable_validation_only(self):
        panel = dict(panel="validation", checkpoints={str(s): self.ctrl for s in STEPS})
        record = dict(design="position-replay-v1", seed=7614, plan=PLAN, online=ONLINE,
                      panels=dict(validation=panel, fresh={}))
        self.assertIs(selection(20, record), panel)
        for n, key, value in ((19, "seed", 7614), (20, "seed", 7613), (20, "plan", "x"),
                              (20, "online", "x"), (20, "panels", dict(validation=panel, confirm={}))):
            with self.assertRaises(ValueError):
                selection(n, dict(record, **{key: value}))
