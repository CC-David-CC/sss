"""Continue the three archived address histories on the original stack."""

import argparse
from copy import deepcopy
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, order, tables
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import batches, panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_address import update
from .reader_ba_frozen import check_private, reference
from .reader_ba_long import require, restore, unpack
from .reader_compose import encode, take
from .reader_compose_run import restart
from .reader_credit import stream_checkpoint
from .reader_substeps import PIN, initialized, verify_step
from .reader_substeps_eval import prepare_tests, probe
from .structured_horizon import snapshot
from .structured_smoke import clock

STEPS = {2304: (3072, 4608, 6144), 6144: (9216, 12288)}


def original_scores(boundary):
    """Project the richer V reading onto precisely the original two panels."""
    scores = {}
    for split in ("practice", "validation"):
        item = deepcopy(boundary[split]["fields"]["26"])
        count = len(item["groups"])
        del item["block4"]
        for stage in item["stages"]:
            del stage["parts"]
        scores[split] = dict(calls=2*count, cells={"familiar": item})
    return scores


def run(folder, seed, start, parent, source, target, device, *, mini=False):
    begin = clock(device)
    data = panels()
    plan = batches(seed, "staged", 12288)
    cases = training(data, True)
    cfg = parent["design"]
    first = start == (2 if mini else 2304)
    steps = (3, 5) if mini else STEPS[start]
    practice = digest([r.inputs() for r in cases])
    require(cfg["cell"] == "packet_route" and cfg["seed"] == seed and cfg["device"] == device
            and cfg["torch"] == str(torch.__version__) and cfg["practice"] == practice
            and parent["rows"][-1]["step"] == start and digest(data) == PIN, "Different experiment")
    if first:
        ids = [i for _, b in plan[:start] for i in b]
        require(cfg["tables"] == digest(tables()) and cfg["order"] == digest(ids)
                and ids == order(seed)[:start*8], "Changed address order")
    else:
        require(cfg["order"] == digest(plan[:start]) and cfg["panels"] == PIN
                and cfg["root"] == reference(seed, "packet_route", [])["sha256"], "Wrong stream")
    net, opt = initialized(seed, True, device, mini)
    require(identity(net) == cfg["initial"] and (mini or cfg["parameters"] == 30451712), "Wrong start")
    bank = encode(cases, device)
    indices = torch.tensor([b for _, b in plan[:steps[-1]]], device=device)
    prepared = prepare_tests({k: v[:2] for k, v in data.items()} if mini else data)
    ready = clock(device)
    state = unpack(source.read(400000001), parent["sha256"], parent)
    restore(net, opt, state, device)
    restored = clock(device)
    boundary = probe(net, prepared, device, False)
    require((original_scores(boundary) if first else boundary) == parent["rows"][-1]["scores"],
            "Original reading changed")
    checked = clock(device)
    proof = restart(net, opt, [take(bank, i) for i in indices[start:start+2]], "route", device, advance=update)
    require(full_match(snapshot(net, opt, cfg, state["run"], device), state), "Failed rollback")
    del state
    proof.update(split=start+1, step=start+2)
    design = dict(seed=seed, arch="packet", cell="packet_route", schedule="p4_resume", start=start,
                  steps=list(steps), initial=cfg["initial"], restart=proof, parameters=cfg["parameters"],
                  torch=str(torch.__version__), device=device, panels=PIN, parent=parent["sha256"],
                  root=cfg.get("root", parent["sha256"]), order=digest(plan[:steps[-1]]),
                  tokens=(steps[-1]-start)*800, practice=practice, mini=mini)
    report = dict(design=design, setup_s=ready-begin, restore_s=restored-ready,
                  boundary_s=checked-restored, split_s=clock(device)-checked, boundary=boundary, rows=[])
    folder.mkdir()
    print("verified", seed, start, parent["sha256"], proof, flush=True)
    cursor, trained = start, 0.
    for step in steps:
        mark = clock(device)
        events = [update(net, opt, take(bank, v), "route") for v in indices[cursor:step]]
        trained += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, step)
        pin = identity(net)
        scores = probe(net, prepared, device, step == 12288)
        require(identity(net) == pin and all(p.grad is None for p in net.parameters()), "Probe drift")
        row = dict(step=step, model=pin, train_s=trained, scores=scores,
                   interval=torch.stack(events).mean(0).tolist(),
                   probe_s=clock(device)-mark, elapsed=clock(device)-begin)
        report["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print(seed, step, [(k, s["fields"]["26"]["stages"][-1]["exact"],
              sum(s["fields"]["26"]["groups"])) for k, s in scores.items()], row["elapsed"], flush=True)
        cursor = step
    report["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    mark = clock(device)
    report["sha256"] = stream_checkpoint(snapshot(net, opt, design, report, device), target)
    report.update(save_s=clock(device)-mark, elapsed=clock(device)-begin)
    with (folder/"run.json").open("x") as f:
        json.dump(report, f, allow_nan=False, separators=(",", ":"))
    return report


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("parent", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("start", type=int, choices=STEPS)
    p.add_argument("pin")
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    require(min(a.source_fd, a.checkpoint_fd) >= 3 and a.source_fd != a.checkpoint_fd, "Separate streams")
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1, "One GPU required")
    torch.cuda.set_per_process_memory_fraction(.65)
    record = json.loads((a.parent/"run.json").read_bytes())
    pin, size = (a.parent/"ready").read_text().split()
    require((a.parent/"ready").read_bytes() == (a.parent/"archive.ok").read_bytes()
            and 365000000 < int(size) < 400000000 and a.pin == pin == record["sha256"]
            and (a.parent/"aggregate.checked").is_file(), "Missing receipt")
    if a.start == 2304:
        public = reference(a.seed, "packet_route", [])
        require(public["sha256"] == pin, "Original seal mismatch")
        check_private({k: v for k, v in record.items() if k not in ("sha256", "save_s", "elapsed")}, public)
    with os.fdopen(a.source_fd, "rb") as source, os.fdopen(a.checkpoint_fd, "wb") as target:
        run(a.folder, a.seed, a.start, record, source, target, "cuda")


if __name__ == "__main__":
    main()
