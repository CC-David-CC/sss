"""One registered order block, retaining the original supervised updates and probes."""

import argparse
import gc
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import READINGS, batches, panels
from sss.suites.ascii_school.reader_substeps_order import ENDS, SWITCH, block_plan, parent
from .dnpa_probe import identity
from .reader_ba_long import require, restore
from .reader_compose import encode, take
from .reader_credit import stream_checkpoint
from .reader_substeps import PIN, verify_step
from .reader_substeps_compare import advance, read_report, write_row
from .reader_substeps_eval import prepare_tests, probe
from .reader_substeps_fields import field_bank, read_frame
from .reader_substeps_order import require_rng, start
from .reader_substeps_order_replay import originals
from .structured_continuation import check_split
from .structured_horizon import snapshot
from .structured_smoke import clock


def layout(block, mini):
    init, stream, phase, end = block
    plan = block_plan(*block)
    if mini:
        # Two V, two F, six C per later block. Rotate the same six batches.
        short = plan[:2]
        if end >= SWITCH:
            short += plan[12288:12290]
        if end in ENDS:
            # Sample unrotated windows, including for historical parents.
            base = batches(stream, "staged", end)
            for i in range(SWITCH, end, 12288):
                part = base[i:i+6]
                short.extend(part[phase*2:]+part[:phase*2])
        plan = short
    width = (2 if end <= SWITCH else 6) if mini else 12288
    cursor = len(plan)-width
    steps = [len(plan)] if mini else [s for s in READINGS if cursor < s <= end]
    if not cursor:
        steps.insert(0, 0)
    require(len({task for task, _ in plan[cursor:]}) == 1, "Mixed block")
    return plan, cursor, steps


def validate(block, earlier, pin, design, prefix):
    _validate(parent(*block), earlier, pin, design, prefix)


def _validate(prev, earlier, pin, design, prefix):
    cfg = earlier["design"]
    require(prev is not None and earlier["sha256"] == pin and cfg["steps"][-1] == len(prefix)
            and cfg["order"] == digest(prefix) and earlier["rows"][-1]["step"] == len(prefix)
            and all(cfg[k] == design[k] for k in ("seed", "arch", "initial", "mini", "device", "torch",
                                                  "parameters", "panels", "practice", "recompute")),
            "Different parent or stream")
    if isinstance(prev, str):
        require(cfg["schedule"] == "staged" and (design["mini"] or pin == prev)
                and cfg["fields"] == design["fields"], "Different historical parent")
    else:
        require(cfg["schedule"] == "order" and cfg["block"] == list(prev)
                and all(cfg[k] == design[k] for k in ("rng", "fields", "composition", "omitted")),
                "Different order block")


def run(folder, block, sink, device, *, incoming=None, mini=False):
    begin = clock(device)
    return _run(folder, block, sink, device, incoming, mini, begin, layout(block, mini), parent(*block))


def _run(folder, block, sink, device, incoming, mini, begin, schedule, prev):
    plan, cursor, steps = schedule
    init, stream, phase, end = block
    require((incoming is None) == (prev is None), "Wrong parent presence")
    data = panels()
    one, two = training(data, True), training(data, False, OMIT)
    require(digest(data) == PIN and (len(one), len(two)) == (1536, 2304)
            and all(r.ops != OMIT for r in two), "Changed practice")
    banks = dict(V=encode(one, "cpu"), F=field_bank(one), C=encode(two, "cpu"))
    prepared = prepare_tests({k: v[:2] for k, v in data.items()} if mini else data)
    task = plan[cursor][0]
    indices = torch.tensor([ids for _, ids in plan[cursor:]])

    def item(i):
        batch = take(banks[task], indices[i-cursor])
        return task, tuple(x.to(device) if x is not None else None for x in batch)

    # The follow-up uses the same construction and generator state as its 49,152 block.
    initial_block = (*block[:3], min(end, ENDS[-1]))
    net, opt, origin = start(initial_block, device, mini=mini)
    design = dict(arch="packet", schedule="order", seed=init, stream=stream, phase=phase, block=list(block),
                  task=task, start=cursor, steps=steps, mini=mini, initial=origin["initial"], rng=list(origin["rng"]),
                  parameters=sum(p.numel() for p in net.parameters()), device=device, torch=str(torch.__version__),
                  order=digest(plan), panels=PIN, practice=digest([r.inputs() for r in one]),
                  fields=digest([banks["F"][i].tolist() for i in (0, 2)]), recompute=[1, 2, 3, 5],
                  omitted=list(OMIT), composition=digest([r.inputs() for r in two]), tokens=800*len(indices))
    ready = restored = checked = clock(device)
    if incoming:
        earlier, pin, size, source = incoming
        _validate(prev, earlier, pin, design, plan[:cursor])
        design.update(parent=pin, boundary=earlier["rows"][-1]["model"])
        restore(net, opt, read_frame(source, pin, size, earlier, False), device)
        require_rng(device, design["rng"])
        restored = clock(device)
        require(probe(net, prepared, device, True) == earlier["rows"][-1]["scores"], "Different boundary")
        checked = clock(device)
        print("verified boundary", cursor, pin, flush=True)

    modes = iter((False, False, True))
    proof = check_split(net, opt, [item(cursor), item(cursor+1)], device,
                        advance=lambda n, o, b: advance(n, o, b, recompute=next(modes)))
    proof.update(split=cursor+1, step=cursor+2)
    design["restart"] = proof
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    if incoming:
        restore(net, opt, read_frame(source, pin, size, earlier, True), device)
    else:
        del net, opt
        net, opt, reset = start(block, device, mini=mini)
        require(origin == reset and not opt.state, "Initialization drift")
    require_rng(device, design["rng"])
    print("verified order restart", block, proof, flush=True)
    folder.mkdir(mode=0o700)
    report = dict(design=design, setup_s=ready-begin, restore_s=restored-ready,
                  boundary_s=checked-restored, split_s=clock(device)-checked, rows=[])
    trained, previous = 0., cursor
    for step in steps:
        mark = clock(device)
        events = []
        for i in range(previous, step):
            events.append(advance(net, opt, item(i)))
            if i == cursor+1:
                verify_step(net, opt, cursor+2)
                require(identity(net) == proof["model"], "Measured updates diverged")
                print("verified measured AdamW step", cursor+2, proof["model"], flush=True)
        trained += clock(device)-mark
        mark = clock(device)
        if step:
            verify_step(net, opt, step)
        model = identity(net)
        full = step == steps[-1]
        scores = probe(net, prepared, device, full)
        interval = {task: dict(count=len(events), mean=torch.stack(events).mean(0).tolist())} if events else {}
        row = dict(step=step, model=model, train_s=trained, scores=scores, interval=interval,
                   probe_s=clock(device)-mark)
        if full and end == ENDS[-1]:
            mark = clock(device)
            ref = {k: v["native"] for k, v in scores.items()}
            row["originals"] = originals(net, prepared[1], device, ref)
            row["pair_s"] = clock(device)-mark
        require(identity(net) == model and all(p.grad is None for p in net.parameters()), "Probe drift")
        require_rng(device, design["rng"])
        row["elapsed"] = clock(device)-begin
        report["rows"].append(row)
        write_row(folder, row)
        print("order", block, step, model, row["elapsed"], flush=True)
        previous = step
    del banks, prepared, indices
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
    _main(parent, run)


def _main(predecessor, execute):
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    for name in ("init", "stream", "phase", "end"):
        p.add_argument(name, type=int)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    p.add_argument("--source-fd", type=int)
    p.add_argument("--parent", type=Path)
    p.add_argument("--receipt", type=Path)
    p.add_argument("--pin")
    a = p.parse_args()
    block = a.init, a.stream, a.phase, a.end
    resume = predecessor(*block) is not None
    require(all((v is not None) == resume for v in (a.parent, a.source_fd, a.receipt, a.pin)),
            "Parent arguments must match block")
    require(not a.folder.exists() and a.checkpoint_fd >= 3
            and (not resume or a.source_fd >= 3 and a.source_fd != a.checkpoint_fd)
            and torch.cuda.device_count() == 1, "Need new output, dedicated streams and one device")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.0081)
    with os.fdopen(a.checkpoint_fd, "wb") as sink:
        if not resume:
            execute(a.folder, block, sink, "cuda")
            return
        pin, size, _ = a.receipt.read_text().split()
        require(a.pin == pin and 365000000 < int(size) < 400000000, "Wrong receipt")
        earlier = read_report(a.parent)
        with os.fdopen(a.source_fd, "rb") as source:
            execute(a.folder, block, sink, "cuda", incoming=(earlier, pin, int(size), source))


if __name__ == "__main__":
    main()
