"""Read-only assessment of the independent 24-row continuation endpoints."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_replication import SEEDS, bindings, choose, fingerprint
from sss.suites.ascii_school.structured_schedule import STEPS, indices, stream
from sss.suites.ascii_school.structured_selection import restrict
from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_horizon import PRACTICE
from .structured_replication import assess
from .structured_smoke import CELLS, clock
from .structured_teaching import Learner

PANEL = "985c9037d7c84064d54247e16e05ad36ceef34d9563157b69cab4b242981e1c3"


def untouched(used, total=768):
    used = set(used)
    if len(used) != 96 or not used <= set(range(total)):
        raise ValueError("Missing prior selection")
    result = []
    for i in range(0, total, 24):
        block = set(range(i, i+24))
        if block & used:
            if not block <= used:
                raise ValueError("Partial block")
        else:
            result.extend(sorted(block))
    if len(result) < 96:
        raise ValueError("Insufficient fresh families")
    return result[:96]


def fresh():
    base = panels(extra=7*768, heldout=768)
    reduced = restrict(base)
    excluded = {key for split in ("practice", "validation") for g in reduced[split] for key in bindings(g)}
    prior = choose(reduced["heldout"], excluded)
    ids = untouched(prior)
    selected = [base["heldout"][i] for i in ids]
    if fingerprint(selected) != PANEL:
        raise ValueError("Changed fresh panel")
    return selected, fingerprint(base["validation"]), digest(prior), digest(ids)


def replay():
    check = sha256()
    for example in stream():
        check.update(example)
    if check.hexdigest() != PRACTICE:
        raise ValueError("Practice generator drift")
    return check.hexdigest()


def verify(state, report, seed, cell, mode, validation):
    d = state["design"]
    rows = state["run"]["rows"]
    if (seed not in SEEDS or cell not in CELLS[2:] or mode not in ("repeat", "new")
            or d != state["run"]["design"] or d != report["design"] or rows != report["rows"]
            or (seed, cell, mode, "main") != (d["seed"], d["cell"], d["mode"], d["fork"])
            or d["practice"] != PRACTICE or d["order"] != digest(indices(seed, mode == "new"))
            or d["validation"] != validation or d["parameters"] != 30451712
            or tuple(r["step"] for r in rows) != STEPS or state["cursor"] != STEPS[-1]
            or state["model"] != rows[-1]["model"] or d["initial"] != rows[0]["model"]
            or report["restart"] != state["run"]["restart"] or report["restart"]["step"] != 2):
        raise ValueError("Different continuation")
    if not state["opt"]["state"] or any(int(v["step"]) != STEPS[-1] for v in state["opt"]["state"].values()):
        raise ValueError("Wrong optimizer cursor")


def run(root, seed, cell, mode, device):
    start = clock(device)
    path = root/"endpoint.pt"
    pin = json.loads((root/f"save-{STEPS[-1]}.json").read_bytes())
    if pin["step"] != STEPS[-1] or pin["checkpoint"] != file_sha256(path):
        raise ValueError("Missing endpoint seal")
    report = json.loads((root/"run.json").read_bytes())
    if pin != report["overhead"][-1]:
        raise ValueError("Different receipt")
    state = torch.load(path, weights_only=True, map_location="cpu")
    groups, validation, prior, selection = fresh()
    verify(state, report, seed, cell, mode, validation)
    net = Learner(cell.startswith("packet")).to(device)
    net.load_state_dict(state["net"])
    net.eval()
    if (identity(net) != state["model"] or len(state["opt"]["state"]) != len(list(net.parameters()))):
        raise ValueError("Model mismatch")
    result = assess(net, groups, report["rows"][-1], device)
    if file_sha256(path) != pin["checkpoint"]:
        raise ValueError("Changed source checkpoint")
    return dict(design=state["design"], endpoint=pin["checkpoint"], prior=prior,
                selection=selection, heldout=result, elapsed=clock(device)-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--device", required=True, choices=("cpu", "cuda"))
    p.add_argument("--seed", required=True, type=int, choices=SEEDS)
    p.add_argument("--cell", choices=CELLS[2:], required=True)
    p.add_argument("--mode", choices=("repeat", "new"), required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.65)
    with args.dest.open("x") as f:
        record = run(args.root, args.seed, args.cell, args.mode, args.device)
        json.dump(record, f, allow_nan=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
