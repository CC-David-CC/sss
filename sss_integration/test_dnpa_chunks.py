"""Data-free two-reader fixture. No update, learned predictor or benchmark."""

import argparse
import json
import time
import unittest

import torch
from torch import nn
from torch.nn import functional as F

from .dnpa_chunks import backward


def exercise(steps, device):
    torch.manual_seed(6204)
    dtype = torch.float64 if device == "cpu" else torch.float32
    cell = nn.Linear(128, 128)
    heads = nn.ModuleList([nn.Linear(128, 32), nn.Linear(128, 32)])
    model = nn.ModuleList([cell, heads]).to(device=device, dtype=dtype)
    inputs = torch.randn(steps, 32, 128, device=device, dtype=dtype)
    labels = torch.randint(32, (steps, 2, 32), device=device)
    initial = torch.zeros_like(inputs[0])
    calls = 0

    def transition(h, i):
        nonlocal calls
        calls += 1
        return h + .125 * ((cell(h) + inputs[i]).tanh() - h)

    def read_loss(h, end):
        a, b = labels[end-1]
        return (F.cross_entropy(heads[0](h), a) + F.cross_entropy(heads[1](h), b)) * (4/steps)

    def sync():
        if device == "cuda":
            torch.cuda.synchronize()

    def run(mode, **kwargs):
        nonlocal calls
        calls = 0
        model.zero_grad(set_to_none=True)
        sync()
        if device == "cuda":
            torch.cuda.reset_peak_memory_stats()
            before = torch.cuda.memory_allocated()
        start = time.perf_counter()
        loss, signals = backward(transition, read_loss, initial, steps, 4, mode, **kwargs)
        sync()
        elapsed = time.perf_counter()-start
        peak = torch.cuda.max_memory_allocated()-before if device == "cuda" else None
        g = torch.cat([p.grad.flatten() for p in model.parameters()]).clone()
        return loss, g, signals, dict(calls=calls, seconds=elapsed, extra_peak_bytes=peak)

    loss, ref, targets, _ = run("full", capture=True)
    if set(targets) != set(range(4, steps, 4)):
        raise ValueError("Missing boundary")
    seen = []

    def exact(h, end):
        if h.requires_grad or end in seen:
            raise ValueError("Invalid or repeated boundary")
        seen.append(end)
        return targets[end]

    results = {}
    for mode in ("full", "checkpoint", "chunk", "suffix", "inject"):
        value, g, _, stats = run(mode, future=exact if mode == "inject" else None)
        torch.testing.assert_close(value, loss)
        error = float((g-ref).norm()/ref.norm())
        if not torch.isfinite(g).all() or stats["calls"] != steps*(2 if mode == "checkpoint" else 1):
            raise ValueError("Invalid gradient or forward count")
        if mode in ("full", "checkpoint", "inject") and not error <= 1e-5:
            raise ValueError("Incorrect shared-parameter gradient")
        results[mode] = dict(stats, relative_l2=error, cosine=float(F.cosine_similarity(g, ref, dim=0)))
    if seen != list(range(4, steps, 4)):
        raise ValueError("Boundary coverage mismatch")
    return dict(steps=steps, target_bytes=sum(x.numel()*x.element_size() for x in targets.values()),
                results=results)


class ChunkCredit(unittest.TestCase):
    def test_two_readers(self):
        for n in (8, 64):
            r = exercise(n, "cpu")["results"]
            self.assertLess(r["inject"]["relative_l2"], 1e-12)
            self.assertGreater(r["chunk"]["relative_l2"], .01)
            self.assertGreater(r["suffix"]["relative_l2"], .01)

    def test_final_boundary_and_invalid_credit(self):
        x = torch.ones(1, requires_grad=True)
        def run(steps, future):
            return backward(lambda h, t: 2*h, lambda h, end: h.sum(), x, steps, 4,
                            "inject", future=future)
        run(4, lambda *_: self.fail("No downstream chunk"))
        self.assertEqual(float(x.grad), 16)
        for future in (None, lambda *_: x, lambda *_: torch.ones(2)):
            with self.assertRaises(ValueError):
                run(8, future)
        with self.assertRaises(ValueError):
            run(7, lambda *_: None)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    device = p.parse_args().device
    if device == "cuda":
        if torch.cuda.device_count() != 1:
            raise RuntimeError("One allocated GPU required")
        torch.cuda.set_per_process_memory_fraction(.05)
    torch.use_deterministic_algorithms(True)
    exercise(8, device)
    for n in (8, 64):
        print(json.dumps(exercise(n, device), allow_nan=False))
