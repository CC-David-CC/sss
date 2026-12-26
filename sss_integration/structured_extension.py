"""Fixed development replay and continuation after the first 512 epochs."""

import argparse
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_teaching import panels
from tools.residual.audit_structured_delayed import compact, comparable
from tools.residual.structured_postfit import POST, verify
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_calibration import order, practice_fit
from .structured_delayed import FORK, ROOT, branch_at_fork, optimizer, readout
from .structured_probe import observe
from .structured_smoke import SEED, clock, restart, train
from .structured_switch import minibatch
from .structured_teaching import Learner, batch

STEPS = POST+tuple(range(55296, 98305, 6144))
PARENT = "9f80ecb491ab4562367b3bd5e1e50db6d1469da15e1040faeb1ddd5c8898976c"


def parent(branch, ids):
    path = ROOT/"post-fit/pair.json"
    if file_sha256(path) != PARENT:
        raise ValueError("Changed post-fit anchor")
    r, = [x for x in verify(json.loads(path.read_bytes()))["runs"] if x["branch"] == branch]
    if digest(ids[:POST[-1]*8]) != r["order"]:
        raise ValueError("Changed order")
    return r


def match(row, old, anchor):
    if comparable(compact(row, old)) != comparable(anchor):
        raise ValueError(f'Changed reading at {row["step"]}')


def write_state(net, opt, cursor, info, device, dest):
    """Check a private snapshot before writing once to a file or an archive stream."""
    start = clock(device)
    state = dict(net=net.state_dict(), opt=opt.state_dict(), model=identity(net),
                 cursor=cursor, next_example=8*cursor, design=info, taught=net.taught,
                 cpu=torch.get_rng_state(), gpu=torch.cuda.get_rng_state() if device == "cuda" else None)
    buffer = BytesIO()
    torch.save(state, buffer)
    buffer.seek(0)
    if not full_match(state, torch.load(buffer, map_location="cpu", weights_only=True)):
        raise ValueError("Bad snapshot")
    payload = buffer.getbuffer()
    checksum = sha256(payload).hexdigest()
    checked = clock(device)
    if dest.write(payload) != len(payload):
        raise IOError("Short checkpoint write")
    dest.flush()
    return dict(sha256=checksum, model=state["model"], cursor=cursor, size=len(payload),
                prepare_s=checked-start, write_s=clock(device)-checked)


def run(branch, device, stream, dest):
    start = clock(device)
    ids = order(SEED, False, STEPS[-1]//96)
    prior = parent(branch, ids)
    groups = panels()
    entries = [g["original"] for g in groups["practice"]]
    val = groups["validation"]
    if (digest([asdict(entries[i]) for i in ids[:6144]]) != prior["practice"]
            or digest([{k: asdict(v) for k, v in g.items()} for g in val]) != prior["validation"]):
        raise ValueError("Data changed")
    torch.manual_seed(SEED)
    net = Learner(True).to(device)
    net.taught = True
    opt = optimizer(net)
    bank = batch(entries, device)
    fixed = [minibatch(bank, ids, i) for i in range(96)]
    proof = restart(net, opt, fixed, device)
    if (identity(net) != prior["initial"] or proof != prior["restart"] or opt.state
            or sum(p.numel() for p in net.parameters()) != prior["parameters"]
            or str(torch.__version__) != prior["torch"]):
        raise ValueError("Different replay environment")
    info = {k: prior[k] for k in ("branch", "seed", "records", "parameters", "initial",
                                  "restart", "validation", "practice", "torch")}
    info.update(schedule=list(STEPS), order=digest(ids), parent=PARENT, train_tokens=800*STEPS[-1],
                setup_s=clock(device)-start)
    print(json.dumps(info), file=stream, flush=True)
    previous = None
    cursor, trained = 0, 0.
    for i, step in enumerate(STEPS):
        if cursor == FORK:
            opt = branch_at_fork(net, opt, branch)
        begin = clock(device)
        events = []
        for offset in range(cursor, step, 96):
            batches = [minibatch(bank, ids, j) for j in range(offset, min(offset+96, step))]
            events.extend(train(net, opt, b) for b in batches)
        trained += clock(device)-begin
        net.eval()
        opt.zero_grad(set_to_none=True)
        pin = identity(net)
        row = observe(net, val, device)
        first, strict = readout(net, val, device)
        row.update(step=step, model=pin, train_s=trained, fit=sum(practice_fit(net, fixed)),
                   trace=first, trace_groups=strict, taught=net.taught,
                   practice=torch.stack(events).mean(0).tolist() if events else None,
                   peak=torch.cuda.max_memory_allocated(), elapsed=clock(device)-start)
        if identity(net) != pin:
            raise ValueError("Evaluation changed weights")
        if i < len(POST):
            match(row, previous, prior["rows"][i])
        print(json.dumps(row, allow_nan=False, separators=(",", ":")), file=stream, flush=True)
        print(branch, step, "fit", row["fit"], "original", sum(row["correct"]), "strict",
              sum(row["groups"]), "location", strict, "elapsed", round(row["elapsed"], 2), flush=True)
        previous, cursor = row, step
    return write_state(net, opt, cursor, info, device, dest)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("branch", choices=("continue", "full_ft"))
    p.add_argument("--device", required=True, choices=("cuda",))
    target = p.add_mutually_exclusive_group(required=True)
    target.add_argument("--checkpoint", type=Path)
    target.add_argument("--checkpoint-fd", type=int)
    a = p.parse_args()
    if torch.cuda.device_count() != 1:
        raise ValueError("Expected one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.035)
    torch.cuda.reset_peak_memory_stats()
    with a.out.open("x") as stream:
        with (a.checkpoint.open("xb") if a.checkpoint else open(a.checkpoint_fd, "wb")) as dest:
            result = run(a.branch, a.device, stream, dest)
    if a.checkpoint and file_sha256(a.checkpoint) != result["sha256"]:
        raise ValueError("Checkpoint readback failed")
    with a.out.with_suffix(".receipt.json").open("x") as f:
        print(json.dumps(result, allow_nan=False), file=f)
    print(result, flush=True)


if __name__ == "__main__":
    main()
