import io
import unittest

import torch

from sss.suites.ascii_school.dnpa_pairs import table
from .dnpa_context import Training
from .dnpa_student import batch
from .dnpa_probe import identity


class ContextTest(unittest.TestCase):
    def setUp(self):
        self.data = batch([table("practice", 12000 + i) for i in range(32)], "cpu")

    def test_producer_steps_before_decoder_and_matches_synchronous(self):
        order = []
        early, sync = [Training(6201, name, "cpu") for name in ("early", "context")]
        early.optimizers[0].register_step_post_hook(lambda *_: order.append("producer"))
        early.student.decoder.register_forward_pre_hook(lambda *_: order.append("decoder"))
        for _ in range(3):
            early.update(self.data)
            sync.update(self.data)
        self.assertEqual(order, ["producer", "decoder"] * 3)
        self.assertEqual(identity(early.student), identity(sync.student))
        self.assertEqual(identity(early.predictor), identity(sync.predictor))

    def test_predictor_uses_queries_identity_and_read_but_no_label_or_live_graph(self):
        run = Training(6201, "context", "cpu")
        run.update(self.data)
        run.student.zero_grad(set_to_none=True)
        x = run.student.produce(self.data["facts"])
        keys = self.data["start"][:, None].expand(-1, 2)
        path = self.data["paths"]
        _, weights = run.student.route(self.data["facts"], self.data["start"], path, "fixed")
        head = run.predictor.contextual
        y = head(x, weights, keys, path)
        for altered in (head(x.roll(1, 0), weights, keys, path),
                        head(x, weights, keys.roll(1, 0), path),
                        head(x, weights, keys, path.flip(1)),
                        head(x, weights.flip(1), keys, path.flip(1)).flip(1)):
            self.assertFalse(torch.equal(y, altered))
        y.sum().backward()
        self.assertTrue(all(p.grad is None for p in run.student.parameters()))

    def test_restart_rng_optimizer_and_cursor(self):
        run = Training(6202, "dropout", "cpu", .3)
        run.update(self.data)
        stream = io.BytesIO()
        torch.save(run.snapshot({"seed": 6202}), stream)
        run.update(self.data)
        resumed = Training(6202, "dropout", "cpu", .3)
        stream.seek(0)
        state = torch.load(stream, weights_only=True)
        for seed, step in ((6203, 1), (6202, 0)):
            with self.assertRaises(ValueError):
                resumed.restore(state, {"seed": seed}, step)
        resumed.restore(state, {"seed": 6202}, 1)
        resumed.update(self.data)
        self.assertEqual(identity(run.student), identity(resumed.student))
        self.assertEqual(identity(run.predictor), identity(resumed.predictor))

    def test_frozen_encoder(self):
        run = Training(6201, "zero", "cpu")
        before = [identity(m) for m in (run.student.producer, run.student.digit, run.student.decoder)]
        run.update(self.data)
        after = [identity(m) for m in (run.student.producer, run.student.digit, run.student.decoder)]
        self.assertEqual(before[:2], after[:2])
        self.assertNotEqual(before[2], after[2])

    def test_same_version_adamw_step(self):
        from .dnpa_drift import compare_step
        for arm in ("bp", "zero", "noise"):
            direct = Training(6203, arm, "cpu")
            direct.update(self.data)
            direct.update(self.data)
            replay = Training(6203, arm, "cpu")
            replay.update(self.data)
            row = compare_step(replay, self.data)["parameters"]
            self.assertEqual(identity(replay.student), identity(direct.student))
            if arm == "bp":
                self.assertEqual(row["distance"], 0.)
            if arm == "zero":
                self.assertEqual(row["norm"], 0.)
                self.assertIsNone(row["cosine"])
