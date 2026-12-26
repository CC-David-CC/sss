"""Resume the complete two-operation BA comparison without changing AdamW or order."""

import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ba_long import ARMS, BLOCKS, REFERENCE, indices, schedule
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_ordered import FOLDS
from tools.residual.reader_compose import reduce
from tools.residual.reader_ordered import MEASURES, audit, retained
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_compose import Composer, encode, take
from .reader_compose_eval import evaluate, prepare
from .reader_compose_run import restart
from .reader_credit import stream_checkpoint
from .reader_ordered import update
from .structured_delayed import optimizer
from .structured_horizon import snapshot
from .structured_smoke import clock


def require(ok, message):
    if not ok:
        raise ValueError(message)


def anchor(path, seed, cell):
    require(file_sha256(path) == REFERENCE, "Different original cohort")
    rows = list(map(json.loads, path.read_bytes().splitlines()))
    audit(rows, "BA", 8)
    return rows[schedule().index((seed, cell))]


def source(parent, expected, start, reference):
    record = json.loads((parent/"run.json").read_bytes())
    require(record["sha256"] == expected and record["rows"][-1]["step"] == start, "Wrong parent")
    for name in ("ready", "archive.ok"):
        pin, size = (parent/name).read_text().split()
        require(pin == expected and 365000000 < int(size) <= 400000000, "Unverified parent")
    require((parent/"ready").read_bytes() == (parent/"archive.ok").read_bytes(), "Receipt mismatch")
    public = reduce(parent.parent, parent.name)
    if start == 2304:
        masks = [r["scores"]["validation"]["cells"]["omitted"]["groups"] for r in record["rows"][-2:]]
        public["retention"] = retained(*masks)
        require(public == reference, "Original aggregate changed")
    else:
        require(record["design"]["root"] == reference["sha256"]
                and record["design"]["initial"] == reference["design"]["initial"]
                and record["design"]["cell"] == reference["design"]["cell"]
                and record["design"]["seed"] == reference["design"]["seed"], "Parent branch changed")
    require(json.loads((parent/"aggregate.checked").read_bytes()) == public, "Unaudited results")
    return record


def unpack(payload, expected, parent):
    require(len(payload) <= 400000000 and sha256(payload).hexdigest() == expected
            and parent["sha256"] == expected, "Checkpoint digest mismatch")
    state = torch.load(BytesIO(payload), weights_only=True, map_location="cpu")
    require(state["run"] == {k: v for k, v in parent.items() if k not in ("sha256", "save_s", "elapsed")}
            and state["design"] == parent["design"] and state["cursor"] == parent["rows"][-1]["step"]
            and state["model"] == parent["rows"][-1]["model"], "Checkpoint and readings disagree")
    return state


def restore(net, opt, state, device):
    saved = state["opt"]
    require(saved["param_groups"] == opt.state_dict()["param_groups"], "Changed AdamW settings")
    require(len(saved["state"]) == len(list(net.parameters())) and all(
        int(s["step"]) == state["cursor"] and set(s) == {"step", "exp_avg", "exp_avg_sq"}
        for s in saved["state"].values()), "Bad optimizer clock")
    net.load_state_dict(state["net"])
    opt.load_state_dict(deepcopy(saved))
    torch.set_rng_state(state["cpu"])
    if device == "cuda":
        torch.cuda.set_rng_state(state["gpu"])
    require(identity(net) == state["model"] and full_match(saved, opt.state_dict())
            and torch.equal(torch.get_rng_state(), state["cpu"])
            and (torch.equal(torch.cuda.get_rng_state(), state["gpu"]) if device == "cuda"
                 else state["gpu"] is None), "Restore diverged")


def run(folder, parent, seed, cell, start, incoming, outgoing, device, *, mini=False):
    begin = clock(device)
    arch, signal = cell.split("_", 1)
    require(cell in ARMS and seed in SEEDS and (start == 2 if mini else start in BLOCKS), "Unknown block")
    steps = (3, 5) if mini else BLOCKS[start]
    ids = indices(seed, 2304 if mini else steps[-1])[:8*steps[-1]]
    cfg = parent["design"]
    data = tables()
    cases = training(data, False, FOLDS["BA"])
    require(cfg["seed"] == seed and cfg["cell"] == cell and cfg["omitted"] == [1, 0]
            and cfg["device"] == device and cfg["torch"] == str(torch.__version__)
            and cfg["metrics"] == MEASURES and cfg["tables"] == digest(data)
            and cfg["practice"] == digest([r.inputs() for r in cases])
            and cfg["order"] == digest(ids[:8*start]) and parent["rows"][-1]["step"] == start,
            "Schedule, practice or environment drift")
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    bank = encode(cases, device)
    index = torch.tensor(ids, device=device).view(-1, 8)
    prepared = prepare({k: v[:2] for k, v in data.items()} if mini else data, False, FOLDS["BA"])
    torch.manual_seed(seed)
    net = Composer(arch == "packet", *((32, 64, 4, 8) if mini else ())).to(device)
    opt = optimizer(net)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == cfg["parameters"]
            and (mini or cfg["parameters"] == 30451712), "Different initialization")
    ready = clock(device)
    payload = incoming.read(400000001)
    state = unpack(payload, parent["sha256"], parent)
    del payload
    restore(net, opt, state, device)
    restored = clock(device)
    last = parent["rows"][-1]
    require(evaluate(net, prepared, device, trace_dependency=True) == last["scores"], "Boundary mismatch")
    checked = clock(device)
    proof = restart(net, opt, [take(bank, i) for i in index[start:start+2]], signal, device, advance=update)
    proof.update(split=start+1, step=start+2)
    require(full_match(snapshot(net, opt, cfg, state["run"], device), state), "Failed rollback")
    del state
    design = dict(cfg, start=start, steps=list(steps), order=digest(ids), parent=parent["sha256"],
                  root=cfg.get("root", parent["sha256"]), boundary=last["model"],
                  tokens=(steps[-1]-start)*800, restart=proof)
    record = dict(design=design, setup_s=ready-begin, restore_s=restored-ready,
                  boundary_s=checked-restored, split_s=clock(device)-checked, rows=[])
    folder.mkdir()
    trained = 0.
    cursor = start
    print("verified", seed, cell, cursor, last["model"], proof, flush=True)
    for step in steps:
        mark = clock(device)
        events = [update(net, opt, take(bank, v), signal) for v in index[cursor:step]]
        trained += clock(device)-mark
        mark = clock(device)
        model = identity(net)
        row = dict(step=step, model=model, train_s=trained, interval=torch.stack(events).mean(0).tolist(),
                   scores=evaluate(net, prepared, device, trace_dependency=True))
        require(identity(net) == model and all(p.grad is None for p in net.parameters()), "Model changed")
        row.update(probe_s=clock(device)-mark, elapsed=clock(device)-begin)
        record["rows"].append(row)
        with (folder/f"step-{step}.json").open("x") as f:
            json.dump(row, f, allow_nan=False, separators=(",", ":"))
        cursor = step
        print(cell, step, [(split, k, v["stages"][-1]["exact"], sum(v["groups"]))
                           for split, p in row["scores"].items() for k, v in p["cells"].items()],
              round(row["elapsed"], 2), flush=True)
    record["peak"] = torch.cuda.max_memory_allocated() if device == "cuda" else None
    mark = clock(device)
    record["sha256"] = stream_checkpoint(snapshot(net, opt, design, record, device), outgoing)
    record.update(save_s=clock(device)-mark, elapsed=clock(device)-begin)
    with (folder/"run.json").open("x") as f:
        json.dump(record, f, allow_nan=False, separators=(",", ":"))
    return record


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("parent", type=Path)
    p.add_argument("reference", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("cell", choices=ARMS)
    p.add_argument("start", type=int, choices=tuple(BLOCKS))
    p.add_argument("expected")
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    require(min(a.source_fd, a.checkpoint_fd) >= 3 and a.source_fd != a.checkpoint_fd, "Separate descriptors")
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1, "Need one GPU")
    torch.cuda.set_per_process_memory_fraction(.65)
    ref = anchor(a.reference, a.seed, a.cell)
    parent = source(a.parent, a.expected, a.start, ref)
    with os.fdopen(a.source_fd, "rb") as incoming, os.fdopen(a.checkpoint_fd, "wb") as outgoing:
        run(a.folder, parent, a.seed, a.cell, a.start, incoming, outgoing, "cuda")


if __name__ == "__main__":
    main()
