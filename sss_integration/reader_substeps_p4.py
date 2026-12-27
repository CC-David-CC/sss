"""Continue the three archived address histories on the original stack."""

import argparse
from copy import deepcopy
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, order, tables
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import batches, panels
from sss.suites.ascii_school.reader_substeps_field_switch import FORKS, STRIDE, check_parent, plan as switched, waves
from sss.suites.ascii_school.reader_substeps_long import ANCHORS, FIELD_STEPS, field_plan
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

STEPS = {2304: (3072, 4608, 6144), 6144: (9216, 12288), **FIELD_STEPS}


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


def run(folder, seed, start, parent, source, target, device, *, mini=False, fork=None):
    begin = clock(device)
    composing = fork is not None
    if composing:
        check_parent(parent, fork, start, seed, mini=mini)
    data = panels()
    extended = composing or start in FIELD_STEPS or (mini and start == 5)
    if composing:
        plan = switched(seed, fork)
        if mini:
            plan = plan[:5]+plan[12288:12290]+plan[fork:fork+4]
        steps = (start+(2 if mini else STRIDE),)
    else:
        plan = field_plan(seed) if extended else batches(seed, "staged", 12288)
        if mini and extended:
            plan = plan[:5]+plan[12288:12290]
        steps = ((7,) if extended else (3, 5)) if mini else STEPS[start]
    cases = training(data, True)
    cfg = parent["design"]
    first = start == (2 if mini else 2304)
    practice = digest([r.inputs() for r in cases])
    require(cfg["cell"] == "packet_route" and cfg["seed"] == seed and cfg["device"] == device
            and cfg["torch"] == str(torch.__version__) and cfg["practice"] == practice
            and parent["rows"][-1]["step"] == start and digest(data) == PIN, "Different experiment")
    if first:
        ids = [i for _, b in plan[:start] for i in b]
        require(cfg["tables"] == digest(tables()) and cfg["order"] == digest(ids)
                and ids == order(seed)[:start*8], "Changed address order")
    elif composing:
        require(cfg["order"] == digest(plan[:start]) and cfg["panels"] == PIN
                and cfg["arch"] == "packet", "Different switch prefix")
    elif extended:
        require(cfg["order"] == digest(plan[:start]) and cfg["panels"] == PIN and cfg["mini"] == mini
                and cfg["schedule"] == ("p4_resume" if start in (5, 12288) else "p4_fields")
                and (mini or (parent["sha256"] if start == 12288 else cfg["anchor"]) == ANCHORS[seed]),
                "Wrong field parent")
    else:
        require(cfg["order"] == digest(plan[:start]) and cfg["panels"] == PIN
                and cfg["root"] == reference(seed, "packet_route", [])["sha256"], "Wrong stream")
    net, opt = initialized(seed, True, device, mini)
    require(identity(net) == cfg["initial"] and (mini or cfg["parameters"] == 30451712), "Wrong start")
    advance, condition = update, "route"
    if composing:
        from .reader_ordered import update as compose
        from .reader_substeps_fields import field_bank
        fields = field_bank(cases)
        field_digest = digest([fields[i].tolist() for i in (0, 2)])
        two = training(data, False, OMIT)
        require(cfg["fields"] == field_digest and len(two) == 2304 and all(r.ops != OMIT for r in two),
                "Wrong switch practice")
        composition = digest([r.inputs() for r in two])
        if cfg["schedule"] == "p4_compose":
            require(cfg["composition"] == composition and cfg["omitted"] == list(OMIT)
                    and cfg["objective"] == "both", "Changed composition practice")
        bank = encode(two, device)
        advance, condition = compose, "both"
    elif extended:
        from .reader_substeps_fields import field_bank
        bank = field_bank(cases)
        field_digest = digest([bank[0].tolist(), bank[2].tolist()])
        require(start in (5, 12288) or cfg["fields"] == field_digest, "Changed field targets")
        bank = tuple(v.to(device) if v is not None else None for v in bank)
    else:
        bank = encode(cases, device)
    indices = torch.tensor([b for _, b in plan[:steps[-1]]], device=device)
    prepared = prepare_tests({k: v[:2] for k, v in data.items()} if mini else data)
    ready = clock(device)
    state = unpack(source.read(400000001), parent["sha256"], parent)
    restore(net, opt, state, device)
    restored = clock(device)
    boundary = probe(net, prepared, device, composing or (extended and not mini))
    require((original_scores(boundary) if first else boundary) == parent["rows"][-1]["scores"],
            "Original reading changed")
    checked = clock(device)
    proof = restart(net, opt, [take(bank, i) for i in indices[start:start+2]], condition, device, advance=advance)
    require(full_match(snapshot(net, opt, cfg, state["run"], device), state), "Failed rollback")
    del state
    proof.update(split=start+1, step=start+2)
    design = dict(seed=seed, arch="packet", cell="packet_route", schedule="p4_resume", start=start,
                  steps=list(steps), initial=cfg["initial"], restart=proof, parameters=cfg["parameters"],
                  torch=str(torch.__version__), device=device, panels=PIN, parent=parent["sha256"],
                  root=cfg.get("root", parent["sha256"]), order=digest(plan[:steps[-1]]),
                  tokens=(steps[-1]-start)*800, practice=practice, mini=mini)
    if extended:
        design.update(schedule="p4_fields", fields=field_digest, anchor=cfg.get("anchor", parent["sha256"]))
    if composing:
        design.update(schedule="p4_compose", fork=fork, field_parent=cfg.get("field_parent", parent["sha256"]),
                      composition=composition, omitted=list(OMIT), objective=condition)
    report = dict(design=design, setup_s=ready-begin, restore_s=restored-ready,
                  boundary_s=checked-restored, split_s=clock(device)-checked, boundary=boundary, rows=[])
    folder.mkdir()
    print("verified", seed, start, parent["sha256"], proof, flush=True)
    cursor, trained = start, 0.
    for step in steps:
        mark = clock(device)
        events = []
        for i, v in enumerate(indices[cursor:step], cursor):
            events.append(advance(net, opt, take(bank, v), condition))
            if extended and i == start+1:
                verify_step(net, opt, start+2)
                require(identity(net) == proof["model"], "First two measured updates diverged")
                print("verified measured AdamW step", start+2, proof["model"], flush=True)
        trained += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, step)
        pin = identity(net)
        scores = probe(net, prepared, device, extended or step == 12288)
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
    p.add_argument("start", type=int)
    p.add_argument("--field-end", type=int, choices=FORKS)
    p.add_argument("pin")
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    require(a.start in STEPS if a.field_end is None else (a.field_end, a.start) in waves(), "Wrong block")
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
        run(a.folder, a.seed, a.start, record, source, target, "cuda", fork=a.field_end)


if __name__ == "__main__":
    main()
