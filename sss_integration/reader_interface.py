"""Frozen alphabet and rank interventions for explicit record readers."""

import argparse
from pathlib import Path
import json

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.reader_transfer import SEEDS, VARIANTS, panel, single
from sss.suites.ascii_school.structured_teaching import STOP
from tools.residual.reader_evidence import check
from .dnpa_probe import identity
from .reader_transfer import CELLS, WIDTH, score
from .structured_smoke import clock
from .structured_teaching import Learner, batch


def recode(tokens, rotation):
    x = tokens.clone()
    values = x[:, 5:-1:4]
    if not ((values >= 20) & (values <= 22)).all():
        raise ValueError("Validation atoms only")
    values.copy_(8+4*((values-20+rotation) % 3))
    return x


def inverse(outputs, rotation):
    y = outputs.clone()
    v = y[:, 0]
    allowed = (v == 8) | (v == 12) | (v == 16)
    # An unmapped token is an explicit invalid answer, even if its ID was
    # accidentally the ground-truth external payload. Keep the generated stop.
    y[:, 0] = torch.where(allowed, 20+((v-8)//4-rotation) % 3, 31)
    return y


@torch.no_grad()
def intervention(net, x, support, copy):
    if net.training or any(p.requires_grad for p in net.parameters()):
        raise ValueError("Expected frozen reader")
    stages = net(x)
    scores = stages[-1][0][:, 0]

    def finish(first):
        stop = net(x, first)[-1][0][:, 1].argmax(-1)
        return torch.stack((first, stop), 1)

    out = {"free": finish(scores.argmax(-1))}
    values = x[:, 5:-1:4]
    if not copy:
        choices = scores.gather(1, values)
        high = choices.argmax(1, keepdim=True)
        out["higher"] = finish(values.gather(1, high).flatten())
        out["lower"] = finish(values.gather(1, 1-high).flatten())
        out["ties"] = choices[:, 0] == choices[:, 1]
        for j, (logits, facts, weights, _) in enumerate(stages):
            def extract(index):
                v = values.gather(1, index[:, None]).flatten()
                return torch.stack((v, torch.full_like(v, STOP)), 1)
            first = logits[:, 0].argmax(-1)
            stop = net(x, first)[j][0][:, 1].argmax(-1)
            out[f"stage{j}"] = torch.stack((first, stop), 1)
            for name, index in (("helper", facts[:, :, 2].argmax(1)), ("native", weights.argmax(1))):
                out[f"{name}{j}"] = extract(index)
                out[f"{name}{j}_other"] = extract(1-index)
        out["oracle"], out["wrong"] = extract(support), extract(1-support)
    return out


def evaluate(net, groups, copy, device, rotation=None):
    entries = [g[k] for g in groups for k in VARIANTS]
    x, y, support, _ = batch([single(e) for e in entries] if copy else entries, device)
    if rotation is not None:
        x = recode(x, rotation)
    parts = [intervention(net, a, b, copy) for a, b in zip(x.split(64), support.split(64), strict=True)]
    pred = {k: torch.cat([p[k].cpu() for p in parts]) for k in parts[0]}
    truth = y.cpu().view(-1, WIDTH, 2)

    def summarize(outputs):
        return score(truth, outputs.view(-1, WIDTH, 2))[0]

    result = {}
    if not copy:
        result["ties"] = int(pred.pop("ties").sum())
    for k, values in pred.items():
        result[k] = summarize(values if rotation is None else inverse(values, rotation))
    if rotation is not None:
        result["broken"] = summarize(inverse(pred["free"], rotation+1))
    if not copy and (result["oracle"]["strict"] != len(groups) or result["wrong"]["exact"] != 0):
        raise ValueError("Failed extraction controls")
    return result


def load_reader(root, seed, cell, device):
    source = root/str(seed)/cell
    report = json.loads((source/"run.json").read_bytes())
    check(report, seed, cell)
    path = source/"endpoint.pt"
    if file_sha256(path) != report["sha256"]:
        raise ValueError("Wrong endpoint digest")
    state = torch.load(path, map_location="cpu", weights_only=True)
    if (state["cursor"] != report["rows"][-1]["step"] or state["design"] != report["design"]
            or state["run"]["rows"] != report["rows"]):
        raise ValueError("Different reference")
    net = Learner(cell.startswith("packet")).to(device)
    net.load_state_dict(state["net"])
    net.requires_grad_(False).eval()
    pin = identity(net)
    if pin != state["model"] or pin != report["rows"][-1]["model"]:
        raise ValueError("Changed reader")
    return net, report


def run(root, seed, cell, device):
    start = clock(device)
    net, report = load_reader(root, seed, cell, device)
    pin = identity(net)
    copy = cell.endswith("_copy")
    results = {}
    for name, novel in (("pairs", False), ("atoms", True)):
        groups = panel("validation", novel)
        raw = evaluate(net, groups, copy, device)
        previous = report["rows"][-1]["validation"][name]["stages"]
        for j, row in enumerate(previous):
            now = raw["free" if copy or j == len(previous)-1 else f"stage{j}"]
            if (any(row[k] != now[k] for k in ("exact", "strict", "stop", "common"))
                    or any(v != row["edits"][k][metric] for k, e in now["edits"].items()
                           for metric, v in e.items())):
                raise ValueError("Changed free answer")
        results[name] = raw
    results["rotations"] = [evaluate(net, groups, copy, device, k) for k in range(3)]
    if identity(net) != pin or any(p.grad is not None for p in net.parameters()):
        raise ValueError("Changed frozen reader")
    return dict(seed=seed, cell=cell, checkpoint=report["sha256"], model=pin, results=results,
                elapsed=clock(device)-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--cell", choices=CELLS, required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.65)
    with args.dest.open("x") as f:
        json.dump(run(args.root, args.seed, args.cell, args.device), f, allow_nan=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
