"""Count every legal selector decision after training. No directed edges or assessment prompts enter the selector."""

import argparse
from itertools import combinations
import json
from pathlib import Path

import torch

from .conditional import (ARMS, LAYOUTS, SEEDS, ENDPOINTS, configure, features, identity, kc,
                          need, number, restore, settings, symbolic)

SIZE = 22176
PRACTICE = 768


def domain():
    """Return one copy of each legal display and returned key."""
    practice = symbolic("practice").x
    known = {tuple(row) for row in practice.tolist()}
    _, copies = practice.unique(dim=0, return_counts=True)
    need((copies == 2).all().item(), "Expected exactly two copies per practice input")
    need(len(known) == PRACTICE, "Unexpected unique practice count")
    rows, actions, groups, seen = [], [], [], []
    for left in combinations(kc.KEYS, 6):
        right = tuple(i for i in kc.KEYS if i not in left)
        for first in (0, 1):
            rule = kc.Rule(((kc.C + first, left), (kc.D - first, right)))
            for key in kc.KEYS:
                bits = features(rule, key)
                index = int(key in right)
                rows.append(bits)
                actions.append(first ^ index)
                groups.append(2*first + index)
                seen.append(tuple(bits) in known)
    need(len(rows) == len(set(map(tuple, rows))) == SIZE and sum(seen) == PRACTICE,
         "Missing or repeated inputs")
    return torch.tensor(rows, dtype=torch.float32), *map(torch.tensor, (actions, groups, seen))


@torch.no_grad()
def audit(net, inputs):
    """Keep the same targets when intervening on the selector's key."""
    x, y, group, known = inputs
    net.eval()
    correct, classes = {}, []
    for channel in ("real", "denied", "shifted"):
        z = x.clone()
        if channel == "denied":
            z[:, :36:3] = 0
        elif channel == "shifted":
            z[:, :36:3] = x[:, :36:3].roll(1, 1)
        logits = torch.cat([net(b)[0] for b in z.split(504)])
        need(logits.shape == (SIZE, 2) and torch.isfinite(logits).all(), "Invalid output")
        good = logits.argmax(1).eq(y)
        correct[channel] = number(good)
        if channel == "real":
            correct.update(practice=number(good & known), other=number(good & ~known))
            for k in range(4):
                p = group == k
                need(number(p) == SIZE//4, "Uneven equivalence classes")
                # Compare logit differences, independent of adding a common offset.
                margin = logits[p, 1] - logits[p, 0]
                gap = torch.where(y[p].bool(), margin, -margin)
                classes.append(dict(correct=number(good & p), min_true_gap=float(gap.min()),
                                    gap_range=float(margin.max()-margin.min()),
                                    min_abs_gap=float(margin.abs().min())))
    need(correct["denied"] == SIZE//2 and correct["real"] == sum(q["correct"] for q in classes),
         "Selector input leak or unmatched labels")
    return dict(correct=correct, classes=classes)


def run(parent):
    x = domain()
    results = {}
    for seed in SEEDS:
        for layout in LAYOUTS:
            for arm in ARMS:
                key = f"{seed}-{layout}-{arm}"
                result = {}
                spec = settings(layout, seed, arm)
                for step in ENDPOINTS:
                    root = parent/f"pilot-{key}-{step}"
                    record = json.loads((root/"aggregate.json").read_bytes())
                    net, _ = restore(root/f"{step}.pt", spec, step)
                    fingerprint = identity(net)
                    need(spec == record["settings"] and
                         fingerprint == record["points"][str(step)]["model"], "Changed selector")
                    result[str(step)] = dict(model=fingerprint, **audit(net, x))
                results[key] = result
    return dict(protocol="sss.finite-key.v1", size=SIZE, practice=PRACTICE, models=results)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    configure()
    results = run(args.parent)
    with args.out.open("x") as f:
        json.dump(results, f, sort_keys=True, separators=(",", ":"), allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
