"""Digest-locked diagnostic for the 24-record calibration. No fitting during probing."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from random import Random

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.structured_teaching import STOP, panels
from .dnpa_probe import identity
from .structured_calibration import CELLS_LONG, SEED, clock, order
from .structured_probe import behavior
from .structured_smoke import restart, train
from .structured_teaching import Learner, batch

MODES = ("trace", "attention", "permuted", "shifted", "wrong", "oracle")


def difference(a, b):
    values = [int(x)-int(y) for x, y in zip(a, b, strict=True)]
    rng = Random(7310)
    n = len(values)
    draws = sorted(sum(rng.choices(values, k=n)) for _ in range(2000))
    return dict(delta=sum(values), low=draws[49], high=draws[1949])


def selectors(trace, attention, support, n):
    return dict(trace=trace, attention=attention, permuted=trace.roll(1),
                shifted=(trace+1) % n, wrong=(support+1) % n, oracle=support)


def measure(outputs, truth):
    masks = {k: (v == truth[k]).all(-1) for k, v in outputs.items()}
    return behavior(outputs, truth), masks["original"], torch.stack(list(masks.values())).all(0)


def extract(tokens, index):
    """Direct payload lookup is not generated text."""
    payload = tokens.gather(1, (5+4*index)[:, None]).squeeze(1)
    return torch.stack((payload, torch.full_like(payload, STOP)), -1)


@torch.no_grad()
def collect(net, tokens, support, matches, patch=None):
    if net.training:
        raise ValueError("Evaluation only")
    rows = []
    for i in range(0, len(tokens), 8):
        x = tokens[i:i+8]
        forced = None if patch is None else F.one_hot(patch[i:i+8], matches.size(1)).float().to(x.device)
        stages = net(x, patch=forced)
        group = []
        for j in range(len(stages)) if patch is None else (len(stages)-1,):
            logits, trace, routes, _ = stages[j]
            first = logits[:, 0].argmax(-1)
            stop = net(x, first, patch=forced)[j][0][:, 1].argmax(-1)
            record = dict(output=torch.stack((first, stop), 1).cpu())
            if patch is None:
                prob = trace[:, :, 2].softmax(-1)
                joint = ((trace[:, :, :2] > 0) == matches[i:i+8]).all(1)
                record.update(trace=prob.argmax(-1).cpu(), attention=routes.argmax(-1).cpu(),
                              mass=prob.gather(1, support[i:i+8, None]).cpu(), match=joint.cpu())
            group.append(record)
        rows.append(group)
    return [{k: torch.cat([b[j][k] for b in rows]) for k in r} for j, r in enumerate(rows[0])]


def stage(data, collected, truth, j):
    outputs = {name: rows[j]["output"] for name, rows in collected.items()}
    score, hit, all_hit = measure(outputs, truth)
    result = dict(free=score, locations={})
    support = data["original"][2].cpu()
    orig = collected["original"][j]
    result.update(mass=float(orig["mass"].mean()), match=orig["match"].sum(0).tolist(),
                  agree=int((orig["trace"] == orig["attention"]).sum()))
    predictions = {}
    for name, rows in collected.items():
        r = rows[j]
        predictions[name] = selectors(r["trace"], r["attention"], data[name][2].cpu(), data[name][3].size(1))
    row_hits = {}
    for mode in MODES:
        hits = {name: pred[mode] == data[name][2].cpu() for name, pred in predictions.items()}
        row_hits[mode] = hits["original"]
        direct = {name: extract(data[name][0].cpu(), pred[mode]) for name, pred in predictions.items()}
        loc = behavior(direct, truth)
        ok = row_hits[mode]
        result["locations"][mode] = dict(rows=int(ok.sum()), all_rows=int(torch.stack(list(hits.values())).all(0).sum()),
                                         direct=loc, row_and_answer=int((ok & hit).sum()),
                                         wrong_row_correct=int((~ok & hit).sum()))
    if (result["locations"]["oracle"]["all_rows"] != len(support)
            or result["locations"]["oracle"]["direct"]["groups"] != len(support)
            or row_hits["wrong"].any()):
        raise ValueError("Diagnostic control failed")
    result["row_effect"] = {m: difference(row_hits["trace"], row_hits[m]) for m in ("attention", "permuted")}
    return result, hit, all_hit, predictions


def diagnostic(net, data, reference, intervene):
    net.eval()
    truth = {k: y.cpu() for k, (_, y, _, _) in data.items()}
    collected = {k: collect(net, x, support, matches) for k, (x, _, support, matches) in data.items()}
    stages = []
    for j, previous in enumerate(reference["stages"]):
        row, hit, complete, selectors_by_edit = stage(data, collected, truth, j)
        if (row["locations"]["attention"]["rows"] != previous["top_row"]
                or any(row["free"][k] != previous[k] for k in ("exact", "groups", "stop", "unique"))
                or any(e[k] != previous["edits"][name][k] for name, e in row["free"]["edits"].items()
                       for k in ("correct", "flips", "both"))):
            raise ValueError("Native outputs changed")
        stages.append(row)
    if hit.int().tolist() != reference["correct"] or complete.int().tolist() != reference["groups"]:
        raise ValueError("Different unpatched answers")
    result = dict(step=reference["step"], model=reference["model"], stages=stages)
    if not intervene:
        return result
    patch_results = {}
    group_masks = {"free": complete}
    for mode in MODES:
        outputs = {k: collect(net, x, support, matches, selectors_by_edit[k][mode])[0]["output"]
                   for k, (x, _, support, matches) in data.items()}
        scores, now, joint = measure(outputs, truth)
        group_masks[mode] = joint
        patch_results[mode] = dict(scores=scores, rescued=int((now & ~hit).sum()), lost=int((~now & hit).sum()),
                                   groups_rescued=int((joint & ~complete).sum()), groups_lost=int((~joint & complete).sum()))
        if mode in ("oracle", "wrong"):
            old = reference["patches"]["support" if mode == "oracle" else "wrong"]
            if old != dict(exact=scores["exact"], rescued=patch_results[mode]["rescued"],
                           lost=patch_results[mode]["lost"]):
                raise ValueError("Fixed interventions changed")
    result.update(patches=patch_results, group_effect={
        m: difference(group_masks["trace"], mask) for m, mask in group_masks.items() if m != "trace"})
    return result


def replay(cell, mode, groups, record, device):
    start = clock(device)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    indices = order(SEED, mode == "new")
    practice = [groups["practice"][j]["original"] for j in indices]
    val = groups["validation"]
    if ((record["cell"], record["diversity"], record["seed"], record["device"]) != (cell, mode, SEED, device)
            or record["order"] != digest(indices) or record["practice"] != digest([asdict(e) for e in practice])
            or record["validation"] != digest([{k: asdict(v) for k, v in g.items()} for g in val])
            or [row["step"] for row in record["rows"]] != [0, 96, 384, 768]):
        raise ValueError("Wrong execution")
    torch.manual_seed(SEED)
    model = Learner(cell.startswith("packet")).to(device)
    model.taught = cell.endswith("_on")
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0003, betas=(.9, .95), weight_decay=.01, foreach=False)
    schedule = [batch(practice[i:i+8], device) for i in range(0, len(practice), 8)]
    data = {k: batch([g[k] for g in val], device) for k in val[0]}
    if record["restart"] != restart(model, optimizer, schedule, device) or optimizer.state:
        raise ValueError("Restart mismatch")
    cursor, rows = 0, []
    for ref in record["rows"]:
        step = ref["step"]
        events = [train(model, optimizer, schedule[i]) for i in range(cursor, step)]
        means = torch.stack(events).mean(0).tolist() if events else None
        if identity(model) != ref["model"] or means != ref["practice"]:
            raise ValueError("Changed state or practice loss")
        result = diagnostic(model, data, ref, step == 768)
        if identity(model) != ref["model"]:
            raise ValueError("State changed while scoring")
        rows.append(result)
        cursor = step
        print(cell, mode, step, "verified", flush=True)
    return dict(cell=cell, diversity=mode, validation=record["validation"], practice=record["practice"],
                order=record["order"], seed=SEED, rows=rows, seconds=clock(device)-start,
                peak=torch.cuda.max_memory_allocated() if device == "cuda" else None)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("original", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    p.add_argument("--index", type=int, nargs="+", choices=range(len(CELLS_LONG)))
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Expected one GPU")
        torch.cuda.set_per_process_memory_fraction(.035)
    args.dest.mkdir(exist_ok=True)
    groups = panels(extra=7*768)
    for i, (cell, mode) in enumerate(CELLS_LONG):
        if args.index is not None and i not in args.index:
            continue
        filename = cell+"-"+mode+".json"
        dest = args.dest / filename
        if dest.exists():
            raise FileExistsError(dest)
        raw = json.loads((args.original / filename).read_bytes())
        result = replay(cell, mode, groups, raw, args.device)
        with dest.open("x") as out:
            json.dump(result, out, separators=(",", ":"), allow_nan=False)
            out.write("\n")


if __name__ == "__main__":
    main()
