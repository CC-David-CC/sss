from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import torch

from sss.suites.ascii_school.reader_context_cues import MASK, bank, exposure
from sss.suites.ascii_school.reader_context_depth import inputs, schedule
from .dnpa_regularization import full_match
from .reader_context import packing, predict
from .reader_context_cues import batch, score, setup
from .reader_context_depth import initialized, run


class CueMechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.data = inputs()
        cls.plans = bank()
        cls.net, _ = initialized(7612, False, "cpu", True)

    @torch.inference_mode()
    def test_score_preference_and_causality(self):
        model = self.net.eval()
        with packing(model, 2, True, local=True):
            qk = torch.zeros((2, 1, 100, 1))
            v = qk.clone()
            v[0] = 1
            values, _, _ = model.layers[0].sequence(qk, qk, v, 24)
            self.assertAlmostEqual(float(values[0, 0, -1, 0]), 1., places=6)
            self.assertAlmostEqual(float(values[1, 0, -1, 0]), .2, places=6)
        with self.assertRaises(ValueError), packing(model, 2, False, local=True):
            self.fail()
        b = batch(self.plans["same"][:2], 3, "latent", "cpu")
        prev = b[2][:, 0].clone()
        with packing(model, 4, True, local=True):
            original = model(b[0], None, prev)[-1][0][:, 0].clone()
            prev[3::4] = MASK
            changed = model(b[0], None, prev)[-1][0][:, 0]
        self.assertTrue(torch.equal(original, changed))
        y = b[2].clone()
        y[3::4] = 0
        reference = predict(model, b, 4, local=True)
        self.assertTrue(full_match(reference, predict(model, (b[0], None, y, None, None), 4, local=True)))

    def test_only_query_instruction_changes(self):
        steps = torch.tensor(schedule(7612, "grouped-open8"))
        masks = exposure(7612, "latent")
        a = setup(dict(seed=7612, mini=True), "explicit", self.data[0], steps, "cpu")
        b = setup(dict(seed=7612, mini=True), "latent", self.data[0], steps, "cpu")
        self.assertTrue(torch.equal(a[2], steps))
        self.assertTrue(torch.equal(b[2]-a[2], torch.tensor(masks)[:, None].expand_as(steps)*1536))
        self.assertTrue(torch.equal(a[1][0][:1536, 0], b[1][0][1536:, 0]))
        self.assertTrue(torch.equal(a[1][0][:1536, 2:], b[1][0][1536:, 2:]))
        self.assertTrue((b[1][0][1536:, 1] == MASK).all())
        for x in b[1][2:]:
            self.assertTrue(torch.equal(x[:1536], x[1536:]))

    @torch.inference_mode()
    def test_control_bounds_and_intersections(self):
        for mode in ("blocked", "no_answers"):
            b = batch(self.plans["other"][:2], 7, mode, "cpu")
            estimates, logs = predict(self.net, b, 8, local=True, blocked=mode == "blocked")
            target = b[2][7::8]
            self.assertEqual(score(estimates, logs, target)[0]["keys_changed"], 0)
            good, complete = score(target, logs, target)
            self.assertTrue(complete.all())
            self.assertEqual(good["shared_answers"], 2)
            reverse = target.view(2, 3, 2)[:, [1, 0, 0]].reshape_as(target)
            bad, complete = score(reverse, logs, target)
            self.assertFalse(complete.any())
            self.assertEqual(bad["swapped"], 2)

    def test_split_after_prefix_observation(self):
        with TemporaryDirectory() as d, patch(
                "sss_integration.reader_context_depth.inputs", return_value=self.data):
            a, b = Path(d)/"a", Path(d)/"b"
            opts = dict(cell="grouped-open8", seed=7613, device="cpu", mini=True)
            uninterrupted = run(a, **opts, cue="latent")
            first = run(b, **opts, cue="latent", until=2)
            with self.assertRaises(ValueError):
                run(b, **opts, cue="explicit", resume=first["checkpoint"])
            resumed = run(b, **opts, cue="latent", resume=first["checkpoint"])
            for row, other in zip(uninterrupted["rows"], resumed["rows"], strict=True):
                for k in ("train_s", "eval_s"):
                    del row[k], other[k]
                self.assertEqual(row, other)
            for x in (uninterrupted, resumed):
                self.assertIn("vs_previous", x["rows"][-1]["cue"]["7"])
                self.assertEqual(x["rows"][-1]["cue"]["blocked"]["shared_answers"], 0)
                self.assertEqual(x["seals"][-1]["sha256"], x["checkpoint"])
            left, right = [torch.load(p/"restart.pt", weights_only=True) for p in (a, b)]
            for k in ("net", "model", "opt", "cursor", "cpu"):
                self.assertTrue(full_match(left[k], right[k]))
            self.assertTrue(full_match(left["run"]["flags"], right["run"]["flags"]))
