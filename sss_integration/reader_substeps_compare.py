"""Matched staged composition, direct and interleaved practice in sealed blocks."""

import argparse
from collections import defaultdict
from functools import partial
import gc
import gzip
import json
import os
from pathlib import Path

import torch
from torch.utils.checkpoint import checkpoint

from sss.records import digest
from sss.suites.ascii_school.reader_ba_long import indices
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import ENDPOINTS, READINGS, SCHEDULES, SEEDS, batches, panels
from .dnpa_probe import identity
from .reader_address import update as single
from .reader_ba_long import require, restore
from .reader_compose import encode, take
from .reader_credit import stream_checkpoint
from .reader_ordered import update as compose
from .reader_substeps import PIN, initialized, verify_step
from .reader_substeps_eval import prepare_tests, probe
from .reader_substeps_fields import field_bank, read_frame
from .structured_continuation import check_split
from .structured_horizon import snapshot
from .structured_smoke import clock


def write_row(folder, row):
    """Keep an exclusive, losslessly compressed copy even for partial blocks."""
    raw = json.dumps(row, allow_nan=False, separators=(",", ":")).encode()
    with (folder/f'step-{row["step"]}.json.gz').open("xb") as f:
        f.write(gzip.compress(raw, compresslevel=3, mtime=0))


def read_report(folder):
    """Read a V/F record or assemble a comparison record from its step digests."""
    report = json.loads((folder/"run.json").read_bytes())
    if "row_digests" not in report:
        require("composition" not in report["design"], "Missing step digests")
        return report
    expected = report.pop("row_digests")
    steps = report["design"]["steps"]
    require("rows" not in report and len(expected) == len(steps) > 0, "Invalid step manifest")
    report["rows"] = []
    for step, pin in zip(steps, expected, strict=True):
        row = json.loads(gzip.decompress((folder/f"step-{step}.json.gz").read_bytes()))
        require(step == row["step"] and digest(row) == pin, "Changed reading")
        report["rows"].append(row)
    return report


def advance(net, opt, item, *, recompute=True):
    task, data = item
    require(task in ("V", "F", "C") and (task == "C") == (data[1] is not None), "Task mismatch")
    layers = [net.layers[i] for i in (0, 1, 2, 4)] if recompute else []
    for layer in layers:
        layer.forward = partial(checkpoint, layer.forward, use_reentrant=False)
    try:
        if task == "C":
            return compose(net, opt, data, "both")
        return single(net, opt, data, "route")
    finally:
        for layer in layers:
            del layer.forward


def stream_plan(seed, schedule, end, mini):
    plan = batches(seed, schedule, end)
    expected = indices(seed, end)
    actual = [i for t, ids in plan if t == "C" for i in ids]
    require(actual == expected[:len(actual)], "BA practice order changed")
    if not mini:
        return plan
    if schedule == "staged":
        return plan[:2]+plan[12288:12290]+plan[24576:24576+4*(end//12288-2)]
    return plan[:4*(end//12288)]


def validate(parent, design, start, plan):
    cfg = parent["design"]
    require(start == parent["rows"][-1]["step"] and cfg["order"] == digest(plan[:start])
            and all(cfg[k] == design[k] for k in ("arch", "seed", "schedule", "mini", "torch", "device",
                                                 "panels", "practice", "fields", "initial", "parameters", "recompute")),
            "Changed parent or stream")
    if design["schedule"] == "staged" and start == (4 if design["mini"] else 24576):
        require(cfg["start"] == start//2 and cfg["steps"][-1] == start, "Expected field practice")
    else:
        require(cfg["composition"] == design["composition"] and cfg["omitted"] == list(OMIT)
                and cfg["start"] == start-(4 if design["mini"] else 12288), "Changed composition")


def run(folder, seed, arch, schedule, end, sink, device, *, incoming=None, mini=False, extension=False):
    begin = clock(device)
    if extension:
        from sss.suites.ascii_school.reader_substeps_persistence import HORIZONS, anchored, plan as continuation
        require((arch, schedule) == ("packet", "staged") and seed in SEEDS and end in HORIZONS
                and incoming is not None, "Unregistered extension")
        parent, pin, _, _ = incoming
        if not mini:
            require(anchored(seed, end, pin, parent), "Different 49152 anchor or 73728 anchor")
        plan = continuation(seed, end)
        if mini:
            plan = plan[:2]+plan[12288:12290]+plan[24576:24576+4*(end//12288-2)]
    else:
        require(seed in SEEDS and schedule in SCHEDULES and arch in ("packet", "sequence") and end in ENDPOINTS
                and (schedule != "staged" or end >= 36864)
                and (incoming is None) == (end == 12288), "Invalid comparison")
        plan = stream_plan(seed, schedule, end, mini)
    return _run_plan(folder, seed, arch, schedule, end, sink, device, incoming, mini, extension, begin, plan)


def _run_plan(folder, seed, arch, schedule, end, sink, device, incoming, mini, extension, begin, plan,
              *, lag_parents=None, presentation=None):
    start = len(plan)-(4 if mini else 12288)
    readings = range(start+3072, end+1, 3072) if extension else READINGS
    steps = ([len(plan)] if mini else [s for s in readings if start < s <= end])
    if not start:
        steps.insert(0, 0)
    data = panels()
    require(digest(data) == PIN, "Different tables")
    one, two = training(data, True), training(data, False, OMIT)
    require(len(one) == 1536 and len(two) == 2304 and all(r.ops != OMIT for r in two), "Wrong census")
    banks = {"V": encode(one, "cpu"), "F": field_bank(one), "C": encode(two, "cpu")}
    prepared = prepare_tests({k: v[:2] for k, v in data.items()} if mini else data)
    ids = torch.tensor([v for _, v in plan[start:]])

    def batch(i):
        if presentation is not None:
            from .reader_substeps_row_order import batch as present
            return present(seed, presentation["arm"], presentation["start"] + i - start, plan[i], device)
        task = plan[i][0]
        return task, tuple(t.to(device) if t is not None else None for t in take(banks[task], ids[i-start]))

    args = seed, arch == "packet", device, mini
    net, opt = initialized(*args)
    params = sum(p.numel() for p in net.parameters())
    require(mini or params == 30451712, "Different model size")
    design = dict(seed=seed, arch=arch, schedule=schedule, start=start, steps=steps, initial=identity(net),
                  parameters=params, torch=str(torch.__version__), device=device, mini=mini, panels=PIN,
                  tokens=(len(plan)-start)*800, order=digest(plan), practice=digest([r.inputs() for r in one]),
                  fields=digest([banks["F"][i].tolist() for i in (0, 2)]), recompute=[1, 2, 3, 5],
                  composition=digest([r.inputs() for r in two]), omitted=list(OMIT))
    if presentation is not None:
        require(incoming and extension and lag_parents is not None
                and (seed, arch, schedule) == (presentation["seed"], "packet", "staged")
                and (mini or start == presentation["start"]) and end == presentation["end"]
                and design["composition"] == presentation["practice"], "Changed practice branch")
        design["presentation"] = presentation
    if lag_parents is not None:
        design["lag_parents"] = lag_parents
    ready = restored = checked = clock(device)
    if incoming:
        parent, pin, size, source = incoming
        require(presentation is not None or "presentation" not in parent["design"],
                "Cannot resume permuted practice as original")
        validate(parent, design, start, plan)
        design.update(parent=pin, boundary=parent["rows"][-1]["model"])
        restore(net, opt, read_frame(source, pin, size, parent, False), device)
        gc.collect()
        restored = clock(device)
        require(probe(net, prepared, device, True) == parent["rows"][-1]["scores"], "Boundary drift")
        gc.collect()
        checked = clock(device)
        print("verified boundary", start, pin, flush=True)

    # Native reference first, then one recomputed update from the serialized split.
    modes = iter((False, False, True))
    proof = check_split(net, opt, [batch(start), batch(start+1)], device,
                        advance=lambda n, o, b: advance(n, o, b, recompute=next(modes)))
    proof.update(split=start+1, step=start+2)
    design["restart"] = proof
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    if incoming:
        restore(net, opt, read_frame(source, pin, size, parent, True), device)
    else:
        del net, opt
        net, opt = initialized(*args)
        require(not opt.state and identity(net) == design["initial"], "Initialization drift")
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    print("verified comparison restart", seed, arch, schedule, proof, flush=True)
    folder.mkdir()
    report = dict(design=design, setup_s=ready-begin, restore_s=restored-ready, boundary_s=checked-restored,
                  split_s=clock(device)-checked, rows=[])
    cursor, trained = start, 0.
    for step in steps:
        mark = clock(device)
        events = defaultdict(list)
        for i in range(cursor, step):
            item = batch(i)
            events[item[0]].append(advance(net, opt, item))
            if i == start+1:
                verify_step(net, opt, start+2)
                require(identity(net) == proof["model"], "Measured updates diverged")
                print("verified measured AdamW step", start+2, proof["model"], flush=True)
        trained += clock(device)-mark
        mark = clock(device)
        if step:
            verify_step(net, opt, step)
        model = identity(net)
        scores = probe(net, prepared, device, step == steps[-1])
        require(identity(net) == model and all(p.grad is None for p in net.parameters()), "Probe drift")
        interval = {t: dict(count=len(values), mean=torch.stack(values).mean(0).tolist())
                    for t, values in events.items()}
        row = dict(step=step, model=model, train_s=trained, scores=scores, interval=interval,
                   probe_s=clock(device)-mark, elapsed=clock(device)-begin)
        report["rows"].append(row)
        write_row(folder, row)
        print(schedule, seed, arch, step, {k: v["count"] for k, v in interval.items()},
              [(k, sum(v["fields"]["26"]["groups"])) for k, v in scores.items()], row["elapsed"], flush=True)
        cursor = step
    del banks, prepared, ids
    gc.collect()
    report["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    mark = clock(device)
    report["sha256"] = stream_checkpoint(snapshot(net, opt, design, report, device), sink)
    report.update(save_s=clock(device)-mark, elapsed=clock(device)-begin)
    manifest = {k: v for k, v in report.items() if k != "rows"}
    manifest["row_digests"] = [digest(r) for r in report["rows"]]
    with (folder/"run.json").open("x") as f:
        json.dump(manifest, f, allow_nan=False, separators=(",", ":"))
    require(read_report(folder) == report, "Step readback mismatch")
    return report


def main():
    from sss.suites.ascii_school.reader_substeps_persistence import HORIZONS
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("arch", choices=("packet", "sequence"))
    p.add_argument("schedule", choices=SCHEDULES)
    p.add_argument("end", type=int, choices=ENDPOINTS+HORIZONS)
    p.add_argument("--extension", action="store_true")
    p.add_argument("--checkpoint-fd", type=int, required=True)
    p.add_argument("--source-fd", type=int)
    p.add_argument("--parent", type=Path)
    p.add_argument("--receipt", type=Path)
    p.add_argument("--pin")
    a = p.parse_args()
    require(a.extension == (a.end in HORIZONS), "Use --extension only for the registered continuation")
    resume = a.end > 12288
    require(all((v is not None) == resume for v in (a.parent, a.source_fd, a.receipt, a.pin)),
            "Need all parent arguments only when resuming")
    require(a.checkpoint_fd >= 3 and (not resume or a.source_fd >= 3 and a.source_fd != a.checkpoint_fd)
            and torch.cuda.device_count() == 1, "Need dedicated streams and one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.0081)
    with os.fdopen(a.checkpoint_fd, "wb") as sink:
        args = a.folder, a.seed, a.arch, a.schedule, a.end, sink, "cuda"
        if not resume:
            run(*args)
            return
        pin, size, _ = a.receipt.read_text().split()
        require(a.pin == pin and 365000000 < int(size) < 400000000, "Wrong receipt")
        parent = read_report(a.parent)
        with os.fdopen(a.source_fd, "rb") as source:
            run(*args, incoming=(parent, pin, int(size), source), extension=a.extension)


if __name__ == "__main__":
    main()
