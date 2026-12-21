import unittest
from collections import Counter
from unittest.mock import patch
import torch
from sss.suites.ascii_school.pointer_steps import (
    partitions,
    encoded,
    examples,
    STEPS,
    BATCH,
    walk,
)
from .ascii_pointer_steps import forward, Progress
from .ascii_school_cuda import materialize
from .ascii_recurrent import repeated
from .test_ascii_loop_scope import tiny


class PointerTest(unittest.TestCase):
    def test_graphs(self):
        p = partitions()
        self.assertEqual(len(set(sum(p.values(), []))), 360)
        for s in ("fixed", "new"):
            panel = encoded(s, 0)
            self.assertEqual(Counter(x[2] for x in panel), {1: 72, 2: 72, 3: 72})
        xs, labels = examples(1)
        self.assertEqual(len(labels), STEPS * BATCH)
        with self.assertRaises(ValueError):
            walk("ABCDEF", "B")

    def test_new_tables_and_scoring(self):
        from .ascii_pointer_train import review

        ids = {k for i in range(30) for k, _, _ in encoded("new", i)}
        self.assertEqual(len(ids), 30 * 216)
        with self.assertRaises(ValueError):
            encoded("new", 30)
        cases = encoded("fixed", 0)[:12]
        for scope in ("inner", "full"):
            m = tiny().eval()
            first = review(m, scope, 3, True, cases, None)
            r = review(m, scope, 3, True, cases, first)["adaptive"]
            self.assertEqual(
                sum(r[k] for k in ("early", "late", "on_time", "timeout")), 12
            )
            self.assertEqual(r["vs_prior"]["lost"], 0)
            self.assertEqual(r["exact"], sum(v["exact"] for v in r["by_hop"].values()))

    def test_gradients_and_shift(self):
        m = tiny()
        xs, labels = examples(1)
        b = [
            (e["lesson_id"], (e["tokens"] + e["targets"][-1:], b"\0" + e["mask"]))
            for e in xs[:6]
        ]
        x, _ = materialize([v for _, v in b], "cpu")
        q = b[0][1][1].index(1) - 1
        for scope in ("full", "inner"):
            m.zero_grad(set_to_none=True)
            progress = Progress(m, scope, 3, labels, q)
            out = progress.run(x)
            torch.testing.assert_close(out, repeated(m, x, 3, 3, scope=scope))
            votes = torch.stack(progress.taps)
            y = x.clone()
            y[:, q + 1 :] = 12
            masked = []
            forward(m, y, scope, 3, q, taps=masked)
            torch.testing.assert_close(votes, torch.stack(masked))
            (progress(b, 12) + out[:, :, 7].mean()).backward()
            self.assertTrue(all(p.grad.norm() > 0 for p in m.parameters()))
            self.assertFalse(progress.taps)

    @torch.no_grad()
    def test_real_early_exit_and_cap(self):
        m = tiny().eval()
        x = torch.tensor([[1, 41, 5], [1, 42, 5], [1, 43, 5], [1, 44, 5]])
        for scope in ("full", "inner"):

            def fake(n, h, j):
                v = torch.zeros(len(h), 12)
                v[0, 6] = 1.0
                return v

            with patch("sss_integration.ascii_pointer_steps.vote", fake):
                sizes = []
                hook = m.layers[3].register_forward_hook(
                    lambda b, t, z: sizes.append(len(z))
                )
                logits, used, capped = forward(m, x, scope, 3, 2, "adaptive")
                hook.remove()
            self.assertEqual(sizes, [4, 3, 2])
            self.assertEqual(used.tolist(), [1, 2, 3, 3])
            self.assertEqual(capped.tolist(), [False, False, False, True])
            for i, k in enumerate(used.tolist()):
                torch.testing.assert_close(
                    logits[i], repeated(m, x[i : i + 1], k, k, scope=scope)[0]
                )
