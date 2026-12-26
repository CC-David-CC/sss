"""Frozen development diagnostic. Decisions precede access to the answer or row labels."""

import argparse
import json
from pathlib import Path
from time import monotonic

import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_ports import CURRICULA, SEEDS, STEPS, controls, panels
from sss.suites.ascii_school.structured_teaching import STOP
from .dnpa_probe import identity
from .reader_transfer import CELLS, VARIANTS, WIDTH, decode, score
from .structured_teaching import Learner, batch


def decisions(routes, helper):
    if (routes.ndim != 2 or routes.size(1) != 2 or helper.shape != routes.shape
            or not torch.isfinite(routes).all() or not torch.isfinite(helper).all()
            or (routes < 0).any() or (routes.sum(1) <= 0).any()):
        raise ValueError("Invalid row evidence")
    hard = F.one_hot(routes.argmax(1), 2).float()
    aux = F.one_hot(helper.argmax(1), 2).float()
    first = torch.zeros_like(hard)
    first[:, 0] = 1
    return dict(hard=hard, soft=routes/routes.sum(1, keepdim=True), helper=aux,
                reverse=1-hard, helper_reverse=1-aux, equal=torch.full_like(hard, .5), first=first)


def compare(base, flags):
    pairs = list(zip(base, flags, strict=True))
    return dict(retained=sum(a*b for a, b in pairs), gained=sum((1-a)*b for a, b in pairs),
                lost=sum(a*(1-b) for a, b in pairs))


def bins(groups, base, flags):
    # Preserve generator order of first occurrence, independent of the symbol permutation.
    blocks = {}
    for g, a, b in zip(groups, base, flags, strict=True):
        rows = g["original"].rows
        key = tuple(sorted(r[-1] for r in rows))
        blocks.setdefault(key, []).append(b-a)
    if not all(len(v) == 16 for v in blocks.values()):
        raise ValueError("Broken pair grouping")
    return [sum(v) for v in blocks.values()]


@torch.inference_mode()
def measure(net, groups, size=64):
    if net.training:
        raise ValueError("Requires a frozen reader")
    examples = [g[k] for g in groups for k in VARIANTS]
    x, y, support, _ = batch(examples, "cpu")
    gold = y.view(-1, WIDTH, 2)
    start = monotonic()
    routes, helpers, free = [], [], []
    for t in x.split(size):
        logits, facts, weights, _ = net(t)[-1]
        routes.append(weights)
        helpers.append(facts[:, :, 2])
        first = logits[:, 0].argmax(-1)
        stop = net(t, first)[-1][0][:, 1].argmax(-1)
        free.append(torch.stack((first, stop), 1))
    observed = monotonic()
    route, helper = torch.cat(routes), torch.cat(helpers)
    choices = decisions(route, helper)
    decided = monotonic()
    free_score, base = score(gold, torch.cat(free).view_as(gold))
    direct = {}
    for name in ("hard", "helper"):
        index = choices[name].argmax(1, keepdim=True)
        value = x[:, 5:10:4].gather(1, index)
        answer = torch.cat((value, torch.full_like(value, STOP)), 1)
        direct[name] = score(gold, answer.view_as(gold))[0]
    oracle = F.one_hot(support, 2).float()
    choices.update(oracle=oracle, wrong=1-oracle)
    scored = {}
    for name, patch in choices.items():
        begin = monotonic()
        result = torch.cat([decode(net, t, p) for t, p in zip(x.split(size), patch.split(size), strict=True)])
        seconds = monotonic()-begin
        outcome, flags = score(gold, result.view_as(gold))
        scored[name] = dict(score=outcome, seconds=seconds, change=compare(base, flags))
        if name == "hard":
            delta = bins(groups, base, flags)
    return dict(panel=digest([e.tokens() for e in examples]), controls=controls(groups),
                free=free_score, free_s=observed-start, choose_s=decided-observed, reads=scored,
                native_ties=int((route[:, 0] == route[:, 1]).sum()),
                helper_ties=int((helper[:, 0] == helper[:, 1]).sum()), direct=direct, delta=delta)


def assess(root, seed, cell, curriculum, expected):
    start = monotonic()
    path = root/"endpoint.pt"
    if file_sha256(path) != expected:
        raise ValueError("Wrong endpoint")
    frozen = torch.load(path, map_location="cpu", weights_only=True)
    design = frozen["design"]
    row = frozen["run"]["rows"][-1]
    if ((design["seed"], design["cell"], design["curriculum"]) != (seed, cell, curriculum)
            or design["parameters"] != 30451712 or tuple(design["steps"]) != STEPS
            or frozen["cursor"] != row["step"] or row["step"] != STEPS[-1]
            or row["model"] != frozen["model"] or design != frozen["run"]["design"]):
        raise ValueError("Wrong reader")
    net = Learner(cell.startswith("packet"))
    net.load_state_dict(frozen["net"])
    net.requires_grad_(False).eval()
    pin = identity(net)
    if pin != frozen["model"]:
        raise ValueError("Changed model")
    del frozen
    loaded = monotonic()
    results = {}
    for name, groups in panels(seed, "validation").items():
        r = measure(net, groups)
        original = row["validation"][name]
        if r["panel"] != original["panel"] or r["controls"] != original["controls"]:
            raise ValueError("Different validation")
        r["gpu_disagreement"] = {}
        for key in ("free", "oracle", "wrong"):
            cpu = r["free"] if key == "free" else r["reads"][key]["score"]
            gpu = original["stages"][-1] if key == "free" else original["patches"][key]
            r["gpu_disagreement"][key] = {k: cpu[k]-gpu[k] for k in ("exact", "strict", "stop")}
        results[name] = r
    if identity(net) != pin:
        raise ValueError("Changed frozen model")
    return dict(seed=seed, cell=cell, curriculum=curriculum, endpoint=expected, model=pin,
                device="cpu", torch=str(torch.__version__), batch=64, results=results,
                setup_s=loaded-start, total_s=monotonic()-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("cell", choices=CELLS[2:])
    p.add_argument("curriculum", choices=CURRICULA)
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = assess(a.root, a.seed, a.cell, a.curriculum, a.expected)
    with a.out.open("x") as f:
        print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=f)
    print(file_sha256(a.out), result["model"], result["total_s"], flush=True)
    for name, r in result["results"].items():
        print(name, r["free"]["strict"], {k: x["score"]["strict"] for k, x in r["reads"].items()},
              r["gpu_disagreement"], flush=True)


if __name__ == "__main__":
    main()
