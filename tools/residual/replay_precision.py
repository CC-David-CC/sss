"""Audit actual embedding and rotary precision in the existing CPU replay."""

import csv
import sys
from collections import Counter
from pathlib import Path

import torch

from sss.suites.ascii_school.attention import validation
from sss_integration.ascii_head_screen import PIN
from sss_integration.ascii_recurrent import repeated

from .needle_move import (
    file_sha256,
    identity,
    load_checkpoint,
    materialize,
    new_model,
    require,
)
from .replay_drop import verify
from .tool_drops import first


@torch.no_grad()
def run(bank, root):
    torch.set_num_threads(1)
    require(file_sha256(bank / "manifest.json") == PIN, "Wrong bank")
    path, p, n, a = verify(
        root / "drop-4202-2002-v1",
        root / "dense-4202-2048-v1",
        "aa2a7147d72f18dfd9e50c13049aae39a82b89715a441cb81b2c0c9f43e6fa4d",
        "67d585895665cbb5f191bb4d9561ce926bb05fd9d63c48f3bc728184e0c0744b",
    )
    require(n == 2002 and p["seed"] == 4202, "Bad capture")
    net = new_model(4202).eval().requires_grad_(False)
    net.load_state_dict(load_checkpoint(path)["weights"])
    require(identity(net) == p["candidate"], "Bad identity")
    panel = validation(bank)
    seen = []
    handle = net.layers[0].register_forward_pre_hook(
        lambda m, args: seen.append(tuple(x.dtype for x in args))
    )
    try:
        for skill in ("weather", "tool_pair", "tool_box"):
            cases = [v for k, v in panel.values() if k == skill]
            require(len(cases) == 32, "Incomplete")
            for mode in ("legacy", "fp32"):
                types = torch.bfloat16 if mode == "legacy" else torch.float32
                results = Counter()
                net.eval_dtype = torch.float32
                for j in range(0, 32, 8):
                    group = cases[j : j + 8]
                    x, _ = materialize(group, "cpu")
                    logits = net(x) if mode == "legacy" else repeated(net, x, 1, 1)
                    require(
                        seen.pop() == (types,) * 3 and torch.isfinite(logits).all(),
                        "Unexpected arithmetic",
                    )
                    if mode == "fp32":
                        ref = net.train()(x)
                        net.eval()
                        require(
                            seen.pop() == (types,) * 3 and torch.equal(ref, logits),
                            "FP32 disagreement",
                        )
                    pred = logits.argmax(-1)
                    results.update(
                        first(pair, z)
                        for pair, z in zip(group, pred.tolist(), strict=True)
                    )
                for error, count in sorted(results.items()):
                    yield {
                        "skill": skill,
                        "mode": mode,
                        "official": a["scores"]["ascii." + skill]["passed"],
                        "first": error,
                        "count": count,
                    }
    finally:
        handle.remove()
    require(identity(net) == p["candidate"] and not seen, "Unexpected mutation")


if __name__ == "__main__":
    rows = list(run(*map(Path, sys.argv[1:])))
    w = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
