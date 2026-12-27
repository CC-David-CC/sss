"""Second staged block. Learn which field to emit without changing the reader."""

import argparse
import gc
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import FIELDS, READINGS, SEEDS, batches, panels
from .dnpa_probe import identity
from .reader_ba_long import require, restore
from .reader_compose import encode, take
from .reader_credit import stream_checkpoint
from .reader_substeps import PIN, advance, initialized, split_test, verify_step
from .reader_substeps_eval import prepare_tests, probe, records
from .structured_horizon import snapshot
from .structured_smoke import clock


def field_bank(cases):
    base = encode(cases, "cpu")
    pairs = [records(base, prompt) for prompt in FIELDS]
    _, _, _, rows, match = base
    return (torch.cat([x for x, _ in pairs]), None, torch.cat([y for _, y in pairs]),
            rows.repeat(3, 1), match.repeat(3, 1, 1, 1))


def read_frame(source, pin, size, parent, last):
    with BytesIO() as buf:
        while buf.tell() < size:
            chunk = source.read(min(size-buf.tell(), 262144))
            require(chunk, "Truncated parent")
            buf.write(chunk)
        require(not last or source.read(1) == b"", "Extra bytes")
        require(sha256(buf.getbuffer()).hexdigest() == pin == parent["sha256"], "Changed parent")
        buf.seek(0)
        # The rollback frame follows a destructive split test with its AdamW
        # buffers released. Decode onto the original devices to avoid keeping
        # a second host copy of every tensor. Restore compares independent
        # optimizer buffers before releasing this frame.
        saved = torch.load(buf, map_location=None if last else "cpu", weights_only=True)
    row = parent["rows"][-1]
    require(saved["run"] == {k: v for k, v in parent.items() if k not in ("save_s", "elapsed", "sha256")}
            and saved["design"] == parent["design"] and saved["model"] == row["model"]
            and saved["cursor"] == row["step"], "Parent observation changed")
    return saved


def run(folder, parent, seed, arch, pin, size, source, stream, device, *, mini=False):
    begin = clock(device)
    start = 2 if mini else 12288
    steps = [4] if mini else [s for s in READINGS if 12288 < s <= 24576]
    order = batches(seed, "staged", 24576)
    data = panels()
    cases = training(data, True)
    cfg = parent["design"]
    require(arch in ("packet", "sequence") and cfg["seed"] == seed and cfg["arch"] == arch
            and cfg["schedule"] == "staged" and cfg["start"] == 0 and cfg["mini"] == mini
            and cfg["device"] == device and cfg["torch"] == str(torch.__version__)
            and cfg["steps"] == ([0, 2] if mini else list(READINGS[:12]))
            and cfg["panels"] == digest(data) == PIN and cfg["practice"] == digest([r.inputs() for r in cases])
            and cfg["order"] == digest(order[:start]) and parent["rows"][-1]["step"] == start
            and cfg["recompute"] == [1, 2, 3, 5], "Wrong staged history")
    prepared = prepare_tests({k: v[:2] for k, v in data.items()} if mini else data)
    bank = field_bank(cases)
    ids = torch.tensor([idx for task, idx in order[12288:] if task == "F"])
    require(ids.shape == (12288, 8), "Changed field budget")

    def batch(i):
        return tuple(x.to(device) if x is not None else None for x in take(bank, ids[i]))

    net, opt = initialized(seed, arch == "packet", device, mini)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == cfg["parameters"]
            and (mini or cfg["parameters"] == 30451712), "Different initial state")
    ready = clock(device)
    restore(net, opt, read_frame(source, pin, size, parent, False), device)
    gc.collect()
    print("verified parent", start, pin, flush=True)
    restored = clock(device)
    require(probe(net, prepared, device, True) == parent["rows"][-1]["scores"], "Boundary replay failed")
    gc.collect()
    print("verified boundary", start, flush=True)
    checked = clock(device)
    proof = split_test(net, opt, [batch(0), batch(1)], device)
    proof.update(split=start+1, step=start+2)
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    print("verified split", proof, flush=True)
    restore(net, opt, read_frame(source, pin, size, parent, True), device)
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    print("verified field restart", seed, arch, proof, flush=True)
    design = dict(cfg, steps=steps, start=start, order=digest(order if not mini else order[:2]+order[12288:12290]),
                  parent=pin, boundary=parent["rows"][-1]["model"], restart=proof,
                  tokens=(steps[-1]-start)*800, fields=digest([bank[0].tolist(), bank[2].tolist()]))
    report = dict(design=design, setup_s=ready-begin, restore_s=restored-ready,
                  boundary_s=checked-restored, split_s=clock(device)-checked, rows=[])
    cursor, trained = start, 0.
    folder.mkdir()
    for step in steps:
        mark = clock(device)
        events = []
        for i in range(cursor, step):
            events.append(advance(net, opt, batch(i-start)))
            if i == start+1:
                verify_step(net, opt, start+2)
                require(identity(net) == proof["model"], "First two field updates diverged")
                print("verified measured AdamW step", start+2, proof["model"], flush=True)
        trained += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, step)
        model = identity(net)
        scores = probe(net, prepared, device, step == steps[-1])
        require(identity(net) == model and all(p.grad is None for p in net.parameters()), "Probe drift")
        row = dict(step=step, model=model, train_s=trained, scores=scores,
                   interval=torch.stack(events).mean(0).tolist(),
                   probe_s=clock(device)-mark, elapsed=clock(device)-begin)
        report["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        print("field", seed, arch, step, [(k, s["fields"]["26"]["stages"][-1]["exact"],
              sum(s["fields"]["26"]["groups"])) for k, s in scores.items()], row["elapsed"], flush=True)
        cursor = step
    del bank, prepared, ids
    gc.collect()
    report["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    mark = clock(device)
    report["sha256"] = stream_checkpoint(snapshot(net, opt, design, report, device), stream)
    report.update(save_s=clock(device)-mark, elapsed=clock(device)-begin)
    with (folder/"run.json").open("x") as f:
        json.dump(report, f, allow_nan=False, separators=(",", ":"))
    return report


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("parent", type=Path)
    p.add_argument("receipt", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("arch", choices=("packet", "sequence"))
    p.add_argument("pin")
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    pin, size, _ = a.receipt.read_text().split()
    require(a.pin == pin and 365000000 < int(size) < 400000000, "Wrong receipt")
    require(min(a.source_fd, a.checkpoint_fd) >= 3 and a.source_fd != a.checkpoint_fd, "Separate streams")
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1, "One GPU required")
    torch.cuda.set_per_process_memory_fraction(.0081)
    history = json.loads((a.parent/"run.json").read_bytes())
    with os.fdopen(a.source_fd, "rb") as source, os.fdopen(a.checkpoint_fd, "wb") as sink:
        run(a.folder, history, a.seed, a.arch, pin, int(size), source, sink, "cuda")


if __name__ == "__main__":
    main()
