"""Recover private paired masks for the secondary replication by exact replay."""

import argparse
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.structured_replication import SEEDS, assessment, development, fingerprint
from .dnpa_probe import identity
from .structured_locator import collect, selectors
from .structured_replication import fit
from .structured_teaching import batch


@torch.no_grad()
def recover(net, groups, record, device):
    held = record["heldout"]
    loc = held["locator"]
    if identity(net) != held["model"] or held["panel"] != fingerprint(groups):
        raise ValueError("Different endpoint or assessment")
    masks = {name: [] for name in ("trace", "wrong", "permuted", "free")}
    for name in groups[0]:
        x, y, support, matches = batch([g[name] for g in groups], device)
        res = collect(net, x, support, matches)[-1]
        idx = selectors(res["trace"], res["attention"], support.cpu(), matches.size(1))
        if name == "original":
            rows = {m: (idx[m] == support.cpu()).int().tolist() for m in ("trace", "attention", "permuted")}
            if any(sum(z) != loc["stages"][-1]["locations"][m]["rows"] for m, z in rows.items()):
                raise ValueError("Row mismatch")
        for m in masks:
            pred = res if m == "free" else collect(net, x, support, matches, idx[m])[-1]
            masks[m].append((pred["output"] == y.cpu()).all(-1))
    answers = {m: torch.stack(z).all(0).int().tolist() for m, z in masks.items()}
    if (answers["free"] != held["groups"] or identity(net) != held["model"]
            or any(sum(z) != loc["patches"][m]["scores"]["groups"] for m, z in answers.items() if m != "free")):
        raise ValueError("Strict group mismatch")
    return dict(model=held["model"], rows=rows, answers=answers)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--device", required=True, choices=("cuda", "cpu"))
    p.add_argument("--seed", type=int, choices=SEEDS)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
    args.dest.mkdir(exist_ok=True)
    practice, val = development()
    groups = assessment()[24]
    for seed in [args.seed] if args.seed else SEEDS:
        name = f"24-{seed}-packet_on.json"
        prior = json.loads((args.source / name).read_bytes())
        net, state = fit("packet_on", seed, practice[24], val[24], args.device)
        if (any(state[k] != prior[k] for k in ("practice", "order", "validation", "restart", "initial"))
                or any(a[k] != b[k] for a, b in zip(state["rows"], prior["rows"], strict=True)
                       for k in ("practice", "model", "correct", "groups"))):
            raise ValueError("Replay did not match")
        result = recover(net, groups, prior, args.device)
        del net
        with (args.dest / name).open("x") as f:
            json.dump(result, f, allow_nan=False)
        print(seed, "verified", flush=True)


if __name__ == "__main__":
    main()
