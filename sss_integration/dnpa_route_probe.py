"""Reconstruct intermediate weights from practice, then score separate route panels."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_routes import routing_panels
from .dnpa_context import clock
from .dnpa_probe import controls, development, intervene, passes
from .dnpa_regularization import full_match, read, write
from .dnpa_route_train import ARMS, PARENTS, Routing, parent, trajectory
from .dnpa_student import batch
from .dnpa_train import schedule, score


@torch.no_grad()
def routing_checks(model, data):
    """Recall addresses given correct prefixes vs actual recurrent choices."""
    facts, paths, truth = data["facts"], data["paths"], data["truth"]
    src, rel, dst = facts.unbind(-1)
    active = truth >= 0
    previous = dst.gather(1, truth.clamp_min(0).flatten(1)).view_as(truth)
    origin = data["start"][:, None, None].expand(-1, paths.size(1), 1)
    nodes = torch.cat((origin, previous[:, :, :-1]), -1)
    keys = model.entity(src) + model.rel(rel)
    q = model.match(model.entity(nodes) + model.rel(paths.clamp_min(0)))
    indices = (q.flatten(1, 2) @ keys.transpose(1, 2)).argmax(-1).view_as(paths)
    free, w = model.route(facts, data["start"], paths, "ste")
    packet = model.produce(facts)
    output = model.greedy(w @ packet)
    generated = (output == data["answer"]).all(-1)
    right = ((free.argmax(-1) == truth) | ~active).all(-1)
    shuffled = w.roll(6, 0)
    return dict(teacher_prefix=((indices == truth) & active).sum((0, 1)).tolist(),
                active=active.sum((0, 1)).tolist(),
                free=((free.argmax(-1) == truth) & active).sum((0, 1)).tolist(),
                correct_with_route=int((right & generated).sum()),
                correct_without_route=int((~right & generated).sum()),
                shuffled_routes=int((model.greedy(shuffled @ packet) == data["answer"]).all(-1).sum()))


def evaluate(model, panel, device):
    data, pairs = panel
    start = clock(device)
    row, hits = score(model, data, "ste")
    edits, families = intervene(model, "ste", *pairs)
    row.update(edits=edits, all_correct=int(families.sum()), controls=controls(model, data, "ste"),
               checks=routing_checks(model, data), passes=passes(model, data, "ste"),
               answers_mask=hits.flatten().int().tolist(), groups_mask=families.int().tolist())
    row["probe_s"] = clock(device) - start
    return row


def replay(path, seed, arm, base, inputs, panels, ids, device):
    curve = json.loads((path / "curve.json").read_text())
    order = schedule(seed, 1536, 384)
    spec = curve["spec"]
    if (spec["order"] != digest(order) or spec["panels"] != ids or spec["seed"] != seed
            or spec["arm"] != arm or spec["parent"] != PARENTS[seed]
            or spec["device"] != device or spec["torch"] != str(torch.__version__)):
        raise ValueError("Changed run")
    run = Routing(seed, arm, base, device)
    indices = torch.tensor(order, device=device)
    probes = []
    for receipt, original in zip(trajectory(run, *inputs, indices), curve["rows"], strict=True):
        for field in ("step", "student", "validation", "nll"):
            if receipt[field] != original[field]:
                raise ValueError(f"Practice replay failed at {run.step} ({field})")
        row = {k: evaluate(run.model, p, device) for k, p in panels.items()}
        probes.append(dict(step=run.step, **row))
    if not full_match(run.snapshot(spec), read(path / "end.pt", curve["checksum"])):
        raise ValueError("Endpoint reconstruction failed")
    write(path / "replay.json", dict(training=curve, observations=probes))
    print(seed, arm, [(p["heldout"]["correct"], p["heldout"]["all_correct"],
                       p["long"]["correct"]) for p in probes], flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("parent", type=Path)
    p.add_argument("root", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--seed", nargs="+", type=int, choices=PARENTS, required=True)
    p.add_argument("--arms", nargs="+", choices=ARMS, default=ARMS)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    groups = routing_panels()
    ids = panel_ids(groups)
    inputs = tuple(batch(groups[k], args.device) for k in ("practice", "validation"))
    panels = {k: (batch(groups[k], args.device), development(groups[k], args.device))
              for k in ("heldout", "long")}
    for seed in args.seed:
        base = parent(args.parent, seed)
        warm = Routing(seed, "router", base, args.device)
        evaluate(warm.model, (inputs[1], development(groups["validation"], args.device)), args.device)
        for arm in args.arms:
            replay(args.root / f"{seed}-{arm}", seed, arm, base, inputs, panels, ids, args.device)


if __name__ == "__main__":
    main()
