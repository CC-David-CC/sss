"""Replay v8 updates against same-state counterfactuals. No held-out scoring."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.dnpa_binding import SEEDS, STEPS, binding_data, schedule
from sss.suites.ascii_school.dnpa_memory import ARMS
from .dnpa_binding import inputs, tensors
from .dnpa_memory import Run
from .dnpa_memory_train import stable
from .dnpa_probe import identity
from .dnpa_readers import ROUTERS, frozen
from .dnpa_regularization import full_match, minibatch, read, write


def comparison(x, ref):
    x, ref = x.flatten().double(), ref.flatten().double()
    n, r = x.norm(), ref.norm()
    return dict(norm=float(n), reference=float(r), distance=float((x-ref).norm()),
                cosine=float(x.dot(ref)/(n*r)) if n*r else None)


def parameters(run):
    return torch.cat([p.detach().flatten() for p in run.model.parameters()])


@torch.no_grad()
def states(run, values, tag, q):
    h, _ = run.model.write(values, tag, q)
    early = h[:, 1]
    for _ in range(64):
        h = run.model.advance(h)
    return dict(write=early, final=h[:, 1])


def rank(h):
    x = h.detach().cpu().double()
    singular = torch.linalg.svdvals(x - x.mean(0))
    energy = singular.square()
    if not energy.sum():
        return 0.
    p = energy[energy > 0]/energy.sum()
    return float((-p*p.log()).sum().exp())


def step(run, batch, entry, probe):
    before = parameters(run)
    initial = states(run, *probe)
    moves = {}
    for arm in ("exact", "chunk"):
        copy = deepcopy(run)
        copy.arm = arm
        copy.update(batch, entry)
        moves[arm] = (parameters(copy)-before, states(copy, *probe))
        del copy
    event = run.update(batch, entry)
    actual = parameters(run)-before
    after = states(run, *probe)
    results = {}
    for arm, (delta, target) in moves.items():
        results[arm] = dict(parameters=comparison(actual, delta),
                            **{k: comparison(after[k]-initial[k], target[k]-initial[k]) for k in after})
    return event, after, results


def replay(root, net, seed, arm, practice, probe, ids, device, anchors):
    run = Run(net, seed, arm, device)
    path = root / f"{seed}-{arm}"
    training = json.loads((path / "curve.json").read_bytes())
    spec = training["spec"]
    order = schedule(seed, "balanced")
    if (spec["panels"] != ids or spec["order"] != digest(order) or spec["parent"] != ROUTERS[seed]
            or (spec["arm"], spec["seed"]) != (arm, seed)):
        raise ValueError("Different training inputs")
    start = states(run, *probe)
    events, rows = [], []
    for i, entry in enumerate(order, 1):
        batch = minibatch(practice, torch.tensor(entry["order"], device=device))
        if i not in STEPS:
            events.append(run.update(batch, entry))
            continue
        event, h, delta = step(run, batch, entry, probe)
        events.append(event)
        point = training["rows"][STEPS.index(i)]
        if (point["step"] != i or identity(run.model) != point["model"]
                or identity(run.pred) != point["predictor"]):
            raise ValueError("Replay drift")
        if arm in ("exact", "chunk"):
            anchors[arm, i] = h
        drift = {a: {k: comparison(h[k]-start[k], anchor[k]-start[k]) for k in h}
                 for (a, t), anchor in anchors.items() if t == i}
        rows.append(dict(step=i, moves=delta, drift=drift, rank={k: rank(v) for k, v in h.items()},
                         model=point["model"], predictor=point["predictor"]))
    if (stable(events) != stable(training["events"]) or
            not full_match(run.state(spec), read(path / "end.pt", training["checksum"]))):
        raise ValueError("Replay changed training trajectory")
    return rows


def main():
    p = argparse.ArgumentParser()
    for name in ("v2", "v3", "study", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Allocate one GPU")
        torch.cuda.set_per_process_memory_fraction(.04)
    panels, ids = binding_data(("practice", "validation"), recurrent=True)
    practice, validation = [tensors(panels[k]["original"], args.device) for k in ("practice", "validation")]
    results = {}
    for seed in SEEDS:
        net = frozen(args.v2, args.v3, seed, args.device)
        probe = (*inputs(net, validation), (torch.arange(192, device=args.device)//12) % 2)
        anchors = {}
        block = {}
        for arm in ARMS:
            block[arm] = replay(args.study, net, seed, arm, practice, probe, ids, args.device, anchors)
            print(seed, arm, [round(x["moves"]["exact"]["parameters"]["cosine"], 4) for x in block[arm]])
        for point in block["exact"]:
            t = point["step"]
            start = states(Run(net, seed, "exact", args.device), *probe)
            point["drift"]["chunk"] = {k: comparison(anchors["exact", t][k]-h, anchors["chunk", t][k]-h)
                                       for k, h in start.items()}
        results[seed] = block
    write(args.out, dict(panels=ids, results=results))


if __name__ == "__main__":
    main()
