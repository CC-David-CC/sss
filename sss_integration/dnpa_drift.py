"""Replay actual AdamW moves and shadow exact steps on the same practice batch."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import independent_panels, panel_ids
from .dnpa_context import Training
from .dnpa_probe import identity
from .dnpa_regularization import (ARMS, CHECKS, SEEDS, full_match, minibatch,
                                  read, schedule, validate_calibration, write)


def stats(x, y):
    a, b = x.flatten().double(), y.flatten().double()
    na, nb = a.norm(), b.norm()
    return dict(norm=float(na), exact_norm=float(nb), distance=float((a - b).norm()),
                cosine=float(a.dot(b) / (na * nb)) if na * nb else None)


@torch.no_grad()
def values(run):
    run.student.eval()
    nodes = torch.arange(256, device=run.device)
    facts = torch.stack((nodes, nodes * 0, nodes), -1)[None]
    return run.student.produce(facts)[0]


def parameters(run):
    return torch.cat([p.detach().flatten() for p in run.up])


def compare_step(run, data):
    """One shadow update with identical weights, moments, dropout and clipping."""
    before = parameters(run)
    representation = values(run)
    cpu = torch.get_rng_state()
    if run.device == "cuda":
        cuda = torch.cuda.get_rng_state()
    shadow = deepcopy(run)
    shadow.arm = "bp"
    shadow.update(data)
    torch.set_rng_state(cpu)
    if run.device == "cuda":
        torch.cuda.set_rng_state(cuda)
    run.update(data)
    return dict(step=run.cursor,
                parameters=stats(parameters(run) - before, parameters(shadow) - before),
                representation=stats(values(run) - representation, values(shadow) - representation))


def replay(path, data, spec, checkpoints, anchors, device):
    seed, arm = spec["seed"], spec["arm"]
    order = schedule(seed, len(data["facts"]), 384)
    if digest(order) != spec["order"]:
        raise ValueError("Changed practice order")
    run = Training(seed, arm, device, spec["dropout"])
    frozen = values(run)
    rows = []
    for indices in torch.tensor(order, device=device):
        batch = minibatch(data, indices)
        if run.cursor + 1 in CHECKS[1:]:
            rows.append(compare_step(run, batch))
            step = run.cursor
            code = values(run)
            if arm == "bp":
                anchors[step] = code
            rows[-1]["displacement"] = stats(code - frozen, anchors[step] - frozen)
            rows[-1]["spread"] = float((code - code.mean(0)).square().mean().sqrt())
            receipt = checkpoints[len(rows)]
            if (receipt["step"] != step or receipt["student"] != identity(run.student)
                    or receipt["predictor"] != identity(run.predictor)):
                raise ValueError(f"Trajectory divergence at step {step}")
        else:
            run.update(batch)
    endpoint = read(path / "step-384.pt", checkpoints[-1]["sha256"])
    if not full_match(endpoint, run.snapshot(spec)):
        raise ValueError("Optimizer or RNG divergence")
    return rows


def main():
    from .dnpa_student import batch

    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    groups = independent_panels()
    ids = panel_ids(groups)
    validate_calibration(args.root, ids)
    practice = batch(groups["practice"], args.device)
    anchors, results = {}, {}
    for arm in ARMS:
        root = args.root / f"{args.seed}-{arm}"
        records = json.loads((root / "curve.json").read_text())
        spec = records["spec"]
        if (spec["panels"] != ids or spec["seed"] != args.seed or spec["arm"] != arm
                or spec["device"] != args.device):
            raise ValueError("Wrong trajectory")
        results[arm] = replay(root, practice, spec, records["rows"], anchors, args.device)
        print(args.seed, arm, [r["parameters"]["cosine"] for r in results[arm]], flush=True)
    write(args.root / f"drift-{args.seed}.json", results)


if __name__ == "__main__":
    main()
