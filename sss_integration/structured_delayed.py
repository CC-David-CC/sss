"""Fixed-horizon continued training on the original 24-record development task."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_teaching import panels
from .dnpa_probe import identity
from .structured_calibration import order, practice_fit
from .structured_probe import observe
from .structured_smoke import SEED, clock, restart, train
from .structured_teaching import Learner, batch

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching"
STEPS = (0, 96, 384, 768, 1152, 1536, 2304, 3072, 4608, 6144, 9216, 12288)
BRANCHES = ("continue", "full_ft", "loss_only", "restart_taught", "packet_off", "sequence_off")
FORK = 768
POST_FIT = STEPS + (15360, 18432, 21504, 24576, 30720, 36864, 43008, 49152)


def optimizer(net):
    if not all(p.requires_grad for p in net.parameters()):
        raise ValueError("Expected all parameters trainable")
    return torch.optim.AdamW(net.parameters(), lr=.0003, betas=(.9, .95),
                             weight_decay=.01, foreach=False)


def branch_at_fork(net, opt, branch):
    if branch not in BRANCHES:
        raise ValueError("Unknown branch")
    net.taught = branch in ("continue", "restart_taught")
    return optimizer(net) if branch in ("full_ft", "restart_taught") else opt


@torch.no_grad()
def readout(net, groups, device):
    """Record the auxiliary support prediction without routing through it."""
    net.eval()
    hits = []
    for key in groups[0]:
        x, _, support, _ = batch([g[key] for g in groups], device)
        picked = torch.cat([net(z)[-1][1][:, :, 2].argmax(-1) for z in x.split(8)])
        hits.append(picked == support)
    return int(hits[0].sum()), int(torch.stack(hits).all(0).sum())


def reference(branch):
    cell = branch if branch in ("sequence_off", "packet_off") else "packet_on"
    return next(r for r in map(json.loads, (ROOT/"calibration/runs.jsonl").read_bytes().splitlines())
                if (r["records"], r["diversity"], r["cell"]) == (24, "repeat", cell))


def check_prefix(row, prior):
    a, b = row["stages"][-1], prior["stages"][-1]
    if (any(row[k] != prior[k] for k in ("model", "step", "practice"))
            or any(a[k] != b[k] for k in ("exact", "stop", "unique", "groups", "top_row"))
            or any(a["edits"][k][f] != v[f] for k, v in b["edits"].items()
                   for f in ("flips", "both", "correct"))):
        raise ValueError("Different calibration prefix")


def extension_parent(branch, indices):
    if branch not in ("continue", "full_ft"):
        raise ValueError("The extension compares the two main trajectories")
    path = ROOT/"full-tuning"/"runs.jsonl"
    d, = [a for a in map(json.loads, path.read_bytes().splitlines()) if a["branch"] == branch]
    if digest(indices[:STEPS[-1]*8]) != d["order"] or tuple(r["step"] for r in d["rows"]) != STEPS:
        raise ValueError("Changed 12,288-step schedule")
    return d["rows"]


def check_extension(row, parent):
    final = row["stages"][-1]
    if (any(row[k] != parent[k] for k in ("step", "model", "practice", "fit", "trace",
                                         "trace_groups", "taught", "patches"))
            or any(final[k] != parent[k] for k in ("exact", "groups", "stop", "unique", "top_row"))
            or any(final["edits"][k][f] != v[f] for k, v in parent["edits"].items()
                   for f in ("flips", "both", "correct"))):
        raise ValueError("Changed post-fit parent")


def run(branch, device, stream, *, post_fit=False):
    start = clock(device)
    ref = reference(branch)
    groups = panels()
    entries = [g["original"] for g in groups["practice"]]
    val = groups["validation"]
    steps = POST_FIT if post_fit else STEPS
    indices = order(SEED, False, steps[-1]//96)
    parent = extension_parent(branch, indices) if post_fit else None
    if (digest(indices[:6144]) != ref["order"]
            or digest([asdict(entries[i]) for i in indices[:6144]]) != ref["practice"]
            or digest([{k: asdict(v) for k, v in g.items()} for g in val]) != ref["validation"]):
        raise ValueError("Practice or evaluation drift")
    torch.manual_seed(SEED)
    net = Learner(branch != "sequence_off").to(device)
    net.taught = ref["cell"].endswith("_on")
    opt = optimizer(net)
    # Keep a single copy of the 768 examples and use identical batches across branches.
    bank = batch(entries, device)
    def get(ids):
        idx = torch.tensor(ids, device=device)
        return tuple(t.index_select(0, idx) for t in bank)

    fixed = [get(indices[i:i+8]) for i in range(0, 768, 8)]
    initial = identity(net)
    check = restart(net, opt, fixed, device)
    count = sum(p.numel() for p in net.parameters())
    if (initial != ref["initial"] or identity(net) != initial or check != ref["restart"]
            or opt.state or count != ref["parameters"]):
        raise ValueError("Invalid starting state")
    info = dict(branch=branch, seed=SEED, records=24, parameters=count,
                initial=initial, restart=check, validation=ref["validation"], order=digest(indices),
                practice=ref["practice"], schedule=list(steps), train_tokens=steps[-1]*800,
                torch=str(torch.__version__))
    print(json.dumps(info), file=stream, flush=True)
    seen = trained = 0
    for i, t in enumerate(steps):
        if seen == FORK:
            opt = branch_at_fork(net, opt, branch)
        begin = clock(device)
        events = []
        for j in range(seen, t, 96):
            data = [get(indices[u:u+8]) for u in range(8*j, 8*min(j+96, t), 8)]
            events.extend(train(net, opt, b) for b in data)
        trained += clock(device)-begin
        net.eval()
        state = identity(net)
        row = observe(net, val, device)
        first, complete = readout(net, val, device)
        row.update(step=t, model=state, train_s=trained, fit=sum(practice_fit(net, fixed)),
                   trace=first, trace_groups=complete, taught=net.taught,
                   practice=torch.stack(events).mean(0).tolist() if events else None)
        if t <= FORK:
            check_prefix(row, ref["rows"][i])
        if parent is not None and t <= STEPS[-1]:
            check_extension(row, parent[i])
        if identity(net) != state:
            raise ValueError("Evaluation changed the model")
        row["elapsed"] = clock(device)-start
        row["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
        print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=stream, flush=True)
        print(branch, t, "fit", row["fit"], "original", sum(row["correct"]), "strict", sum(row["groups"]),
              "location", complete, "elapsed", round(row["elapsed"], 1), flush=True)
        seen = t


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("branch", choices=BRANCHES)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    p.add_argument("--post-fit", action="store_true", help="Replay the pilot and continue to update 49152")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if a.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
        torch.cuda.reset_peak_memory_stats()
    with a.out.open("x") as stream:
        run(a.branch, a.device, stream, post_fit=a.post_fit)


if __name__ == "__main__":
    main()
