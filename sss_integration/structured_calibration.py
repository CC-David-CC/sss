"""Controlled longer practice on repeated versus additional structured graphs."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from random import Random

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_teaching import panels
from sss.suites.ascii_school.structured_selection import restrict
from .dnpa_probe import identity
from .structured_teaching import Learner, batch
from .structured_probe import observe
from .structured_smoke import SEED, CELLS, clock, restart, train

ROOT = Path(__file__).resolve().parents[1]/"docs/residual/structured-teaching/smoke.json"
CELLS_LONG = [(c, d) for i, c in enumerate(CELLS[2:]) for d in (("new", "repeat") if i % 2 else ("repeat", "new"))]


def order(seed, diverse, blocks=8):
    rng = Random(seed)
    return [i+(768*b if diverse else 0) for b in range(blocks) for i in rng.sample(range(768), 768)]


@torch.no_grad()
def practice_fit(net, data):
    net.eval()
    outputs, gold = [], []
    for x, y, _, _ in data:
        pred = net(x)[-1][0][:, 0].argmax(-1)
        stop = net(x, pred)[-1][0][:, 1].argmax(-1)
        outputs.append(torch.stack((pred, stop), -1))
        gold.append(y)
    return (torch.cat(outputs) == torch.cat(gold)).all(-1).int().tolist()


def calibration(cell, diversity, groups, smoke, device):
    begin = clock(device)
    indices = order(SEED, diversity == "new")
    raw = groups["practice"]
    packet, teach = cell.split("_")
    torch.manual_seed(SEED)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    model = Learner(packet == "packet").to(device)
    model.taught = teach == "on"
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0003, betas=(.9, .95), weight_decay=.01,
                                  foreach=False)
    initial = identity(model)
    val = digest([{k: asdict(v) for k, v in g.items()} for g in groups["validation"]])
    count = len(raw[0]["original"].rows)
    practice = digest([asdict(raw[i]["original"]) for i in indices])
    if (initial != smoke["initial"] or count == 24 and val != smoke["panels"]["validation"]
            or digest(indices[:768]) != smoke["order"]):
        raise ValueError("Changed validation or starting conditions")
    schedule = [batch([raw[j]["original"] for j in indices[i:i+8]], device) for i in range(0, len(indices), 8)]
    check = restart(model, optimizer, schedule, device)
    if (count == 24 and check != smoke["restart"]) or optimizer.state or identity(model) != initial:
        raise ValueError("Changed practice restart")
    rows = []
    cursor, trained = 0, 0.
    for t in (0, 96, 384, 768):
        start = clock(device)
        events = [train(model, optimizer, schedule[i]) for i in range(cursor, t)]
        trained += clock(device)-start
        probe = clock(device)
        current = identity(model)
        if count == 24 and t == 96 and current != smoke["final"]:
            raise ValueError("Practice prefix failed to reproduce")
        row = observe(model, groups["validation"], device)
        row.update(step=t, model=current, train_s=trained,
                   first=practice_fit(model, schedule[:6]),
                   recent=practice_fit(model, schedule[max(0, t-6):t]) if t else None,
                   practice=torch.stack(events).mean(0).tolist() if events else None)
        row["probe_s"] = clock(device)-probe
        rows.append(row)
        cursor = t
        print(cell, diversity, t, sum(row["first"]), sum(row["correct"]), sum(row["groups"]),
              round(trained, 3), flush=True)
    return dict(cell=cell, diversity=diversity, seed=SEED, initial=initial, restart=check,
                order=digest(indices), practice=practice, validation=val, device=device,
                parameters=sum(p.numel() for p in model.parameters()), torch=str(torch.__version__),
                records=count, train_tokens=len(indices)*(4+4*count), rows=rows, elapsed=clock(device)-begin,
                peak=torch.cuda.max_memory_allocated() if device == "cuda" else None)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dest", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    p.add_argument("--index", type=int, choices=range(len(CELLS_LONG)))
    p.add_argument("--selection", action="store_true")
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one allocated GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
    args.dest.mkdir(exist_ok=True)
    start = clock(args.device)
    groups = panels(extra=7*768)
    if args.selection:
        groups = restrict(groups)
    elapsed = clock(args.device)-start
    smoke = {r["cell"]: r for r in json.loads(ROOT.read_bytes())}
    for i, (cell, mode) in enumerate(CELLS_LONG):
        if args.selection and mode != "new":
            continue
        if args.index is not None and args.index != i:
            continue
        dest = args.dest/(cell+"-"+mode+".json")
        if dest.exists():
            raise FileExistsError(dest)
        row = calibration(cell, mode, groups, smoke[cell], args.device)
        with dest.open("x") as f:
            json.dump(dict(row, generation_s=elapsed), f, allow_nan=False)


if __name__ == "__main__":
    main()
