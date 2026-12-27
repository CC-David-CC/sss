"""Independent identities for the layer-four value read, using tiny CPU weights."""

import json
import unittest

import torch

from sss.suites.ascii_school.reader_context_depth import inputs
from sss.suites.ascii_school.reader_cue_values import (
    MODES, counterpart, exchange, fingerprints, questions, views,
)
from .dnpa_probe import identity
from .reader_compose import encode
from .reader_context_depth import census
from .reader_cue_values import (
    batch, check_baseline, compare, forward, measure, redirect, selection, summarize,
)
from .reader_substeps import initialized


class TestValueRead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.full = questions()
        cls.groups = {k: v[:48] for k, v in cls.full.items()}
        cls.model = initialized(7612, False, "cpu", True)[0].eval()

    def test_population_and_relabeling(self):
        self.assertEqual(list(self.full["original"]), inputs()[1])
        self.assertEqual(fingerprints(self.full), {
            "original": "15cb5647974820462430a54f697e9c9b1122cacb7bfe59c5c0529d784a34a902",
            "swap": "98e8151f736cddc48a12c4afd5220179944e7beb3a47b89459876e5f6500b447",
            "unrelated": "6cde3d084e10c50338d6f63b2544533631f1ef52bd295dd754d18e59cb83748d",
            "order": "05f79e2359230e661ea3fad2027a15e5b6bff49ddec1030a8b02cfe85edc4c52",
        })
        for r, changed, unrelated, order in zip(*self.full.values(), strict=True):
            self.assertEqual(changed.answer(), counterpart(r).answer())
            self.assertEqual(r.answer(), unrelated.answer())
            self.assertEqual(r.answer(), order.answer())
            for edit in changed, unrelated:
                for a, b in zip(r.table, edit.table, strict=True):
                    self.assertEqual(a[:3], b[:3])
                self.assertEqual(sorted(x[3] for x in edit.table), sorted(x[3] for x in r.table))
        with self.assertRaises(ValueError):
            exchange(r, 0, 0)
        with self.assertRaises(ValueError):
            views(r, r.table)

    @torch.inference_mode()
    def test_redirect_equal_attention_exact_values(self):
        qkv = torch.zeros(2, 100, 3*4, dtype=torch.float64)
        qkv[:, :, 8:] = torch.arange(100, dtype=torch.float64)[None, :, None]
        loc = (torch.tensor([0, 1]), torch.tensor([1, 0]))
        original = torch.full((2, 100, 4), 49., dtype=torch.float64)
        for mode in MODES[1:]:
            out, mass, _ = redirect(qkv, 2, original, loc, mode)
            self.assertTrue(torch.equal(out[:, :98], original[:, :98]))
            self.assertTrue(torch.equal(out[:, 99], original[:, 99]))
            self.assertTrue(torch.allclose(mass, torch.full_like(mass, 1/99)))
            if mode == "sham":
                self.assertTrue(torch.equal(out, original))
                continue
            for i in (0, 1):
                target = mode.removeprefix("weighted_")
                a = i*4+2
                expected = {"payload": a+3, "other": (1-i)*4+5, "relation": a+1}[target]
                if mode.startswith("weighted_"):
                    expected = 49+(4*expected-sum(range(a, a+4)))/99
                self.assertTrue(torch.allclose(out[i, 98], torch.full_like(out[i, 98], expected)))
        self.assertTrue((original == 49).all())

    @torch.inference_mode()
    def test_agrees_with_builtin_patch_and_removes_hooks_on_failure(self):
        net = self.model
        layer = net.layers[3]
        cases = self.groups["original"][:8]
        x, _, y, loc, _ = encode(cases, "cpu")
        positions = selection(x)
        self.assertTrue(torch.equal(positions[0], loc[:, 0]))
        for i, r in enumerate(cases):
            self.assertEqual(int(positions[1][i]), counterpart(r).trace()[0])
        for mode, index in (("payload", 0), ("other", 1)):
            intercepted = forward(net, x, y[:, 0], mode, positions)
            def apply(module, args):
                return (*args[:3], torch.nn.functional.one_hot(positions[index], 24).float())
            hook = layer.register_forward_pre_hook(apply)
            try:
                reference = net(x, None, y[:, 0])[-1][0]
            finally:
                hook.remove()
            self.assertTrue(torch.equal(intercepted[0], reference))
        with self.assertRaisesRegex(ValueError, "Unknown intervention"):
            forward(net, x, y[:, 0], "invalid", positions)
        self.assertFalse(layer.out._forward_pre_hooks)
        self.assertFalse(layer.qkv._forward_hooks)
        x[:, 2:98] = 0
        with self.assertRaises(ValueError):
            selection(x)

    def test_paired_readout_and_frozen_replay(self):
        net, groups = self.model, self.groups
        old, rng = identity(net), torch.get_rng_state()
        expected = census(net, encode(groups["original"], "cpu"))[0]
        measured = measure(net, groups, "cpu")
        check_baseline(measured, expected)
        with self.assertRaises(ValueError):
            check_baseline(measured, dict(expected, exact=expected["exact"]+1))
        for view, row in measured["views"].items():
            self.assertEqual(row["sham_equal"], 48)
            for scores in row["scores"].values():
                for label in ("n", "exact", "stop", "symbol", "foil", "gained", "lost", "changed"):
                    self.assertEqual(scores["all"][label], scores["right"][label]+scores["miss"][label])
                self.assertEqual(scores["all"]["exact"], row["scores"]["native"]["all"]["exact"]+
                                 scores["all"]["gained"]-scores["all"]["lost"])
            for pair in row["paired"].values():
                self.assertEqual(sum(pair[k] for k in ("table_win", "table_tie", "table_loss")), 2)
        json.dumps(measured, allow_nan=False)
        self.assertEqual(identity(net), old)
        self.assertTrue(torch.equal(rng, torch.get_rng_state()))
        with self.assertRaisesRegex(ValueError, "Incomplete tables"):
            measure(net, {"original": groups["original"][:-1]}, "cpu")
        with self.assertRaisesRegex(ValueError, "Evaluation only"):
            batch(net, groups["original"], MODES, "cpu")

    def test_table_direction_and_empty_stratum(self):
        x = torch.arange(48) < 24
        rows = {"symbol": x.long(), "exact": x, "foil": ~x, "hit": x, "stop": x,
                "truth_mass": x.float(), "margin": x.float(), "versus_other": x.float()}
        flip = compare(rows, dict(rows, exact=~x, symbol=(~x).long()))
        self.assertEqual(flip, dict(both=0, left_only=24, right_only=24, changed=48,
                                    table_win=1, table_loss=1, table_tie=0))
        empty = summarize(rows, rows, x & ~x)
        self.assertIsNone(empty["truth_mass"])
        self.assertEqual(empty["n"], 0)
