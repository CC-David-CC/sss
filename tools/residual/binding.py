"""Separate key, row and value effects on development-only lookup prompts."""

import csv
import sys
from collections import Counter
from pathlib import Path

import torch

from sss.suites.ascii_school.attention import probes
from sss.suites.ascii_school.chat import transcript
from sss.suites.ascii_school.exercises import one
from sss_integration.ascii_same_table import oracle
from tools.residual.layer_probe import (
    SEEDS,
    file_sha256,
    identity,
    load_checkpoint,
    new_model,
    read,
    require,
)


def variants(group):
    oracle(group)
    keys = [
        d.split(b"Read the value next to ")[1].split(b".")[0].decode() for d, m in group
    ]
    vals = [d[m.index(1) : -1].decode() for d, m in group]
    for name, k, v in (
        ("original", 0, 0),
        ("keys", 3, 0),
        ("values", 0, 3),
        ("rows", 3, 3),
    ):
        line = "\n".join(keys[(i + k) % 6] + "=" + vals[(i + v) % 6] for i in range(6))
        pairs = [
            transcript(
                one(
                    "lookup",
                    f"Read the value next to {key}. Give it exactly.\n" + line,
                    vals[(i + k + v) % 6],
                    [],
                )
            )
            for i, key in enumerate(keys)
        ]
        oracle(pairs, rotation=k)
        if name == "original":
            require(pairs == group, "Changed control")
        yield name, pairs


@torch.no_grad()
def measure(net, groups):
    counts = {}
    for g in groups:
        treatments = list(variants(g))
        prompts = [list(d[: m.index(1)]) for _, pairs in treatments for d, m in pairs]
        logits = net(torch.tensor(prompts))[:, -1]
        require(torch.isfinite(logits).all(), "Invalid output")
        pred = logits.argmax(-1).reshape(4, 6).tolist()
        initials = [d[m.index(1)] for d, m in g]
        for j, (name, pairs) in enumerate(treatments):
            c = counts.setdefault(name, Counter())
            c["constant_tables"] += len(set(pred[j])) == 1
            for (d, m), old, new in zip(pairs, pred[0], pred[j], strict=True):
                c["queries"] += 1
                c["correct"] += int(new == d[m.index(1)])
                c["same_prediction"] += int(new == old)
                c["base_in_table"] += int(old in initials)
                c["outside"] += int(new not in initials)
                c["same_value"] += int(old in initials and old == new)
                shift = 3 if name in ("values", "rows") else 0
                c["same_row"] += int(
                    old in initials
                    and new == initials[(initials.index(old) + shift) % 6]
                )
    for name, c in counts.items():
        yield dict(variant=name, **c)


def run(root, end):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    groups = probes()
    pins = read(Path(f"docs/residual/dense{end}/sources.json"))
    require([p["seed"] for p in pins] == list(SEEDS), "Missing seed")
    for p in pins:
        s = p["seed"]
        path = root / f"dense-{s}-{end}-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Wrong checkpoint")
        net = new_model(s).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Wrong model")
        for row in measure(net, groups):
            yield dict(seed=s, end=end, **row)


if __name__ == "__main__":
    rows = list(run(Path(sys.argv[1]), int(sys.argv[2])))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
