"""Resume the fixed 7310 pair from archived model, AdamW, RNG and order state."""

import argparse
from copy import deepcopy
from dataclasses import asdict
import gc
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_teaching import panels
from tools.residual.structured_continuation import PIN, PRIOR, chain, history as checked_history, next_steps
from tools.residual.structured_extension import STEPS as PREVIOUS
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_calibration import order, practice_fit
from .structured_delayed import optimizer, readout
from .structured_extension import write_state
from .structured_probe import observe
from .structured_smoke import SEED, clock, restart, train
from .structured_switch import minibatch
from .structured_teaching import Learner, batch

STEPS = next_steps(PREVIOUS[-1])


def read_parent(source, receipt, *, last, original_devices=False):
    if original_devices and not last:
        raise ValueError("Use the host for the initial verification")
    size = receipt["size"]
    data = source.read(size + int(last))
    if len(data) != size or sha256(data).hexdigest() != receipt["sha256"]:
        raise ValueError("Changed archive")
    with BytesIO(data) as frame:
        return torch.load(frame, weights_only=True, map_location=None if original_devices else "cpu")


def host_copy(value):
    """Detach the reference from live AdamW counters as well as device tensors."""
    if isinstance(value, torch.Tensor):
        return value.detach().to("cpu", copy=True)
    if isinstance(value, dict):
        return type(value)((k, host_copy(v)) for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return type(value)(host_copy(v) for v in value)
    return value


def check_split(net, opt, schedule, device, *, advance=train):
    """Destructive split probe. The caller must reload the sealed parent afterward."""
    def state(cursor):
        return dict(cursor=cursor, net=net.state_dict(), opt=opt.state_dict(),
                    cpu=torch.get_rng_state(), gpu=torch.cuda.get_rng_state() if device == "cuda" else None)

    def round_trip(part):
        with BytesIO() as buffer:
            torch.save(part, buffer)
            buffer.seek(0)
            return torch.load(buffer, weights_only=True, map_location="cpu")

    advance(net, opt, schedule[0])
    # Decode the larger component first so its serialized bytes can be
    # released before allocating the saved model. No update between parts.
    split = state(1)
    # Bound the temporary serialized frame. Reassemble the original integer
    # parameter IDs and param groups before the full state comparison.
    source = split.pop("opt")
    keys = list(source["state"])
    if not keys:
        raise ValueError("Missing split moments")
    moments = dict(state={}, param_groups=source["param_groups"])
    for start in range(0, len(keys), 8):
        part = {k: source["state"][k] for k in keys[start:start+8]}
        frame = round_trip(dict(state=part, param_groups=source["param_groups"]))
        if not full_match(frame["param_groups"], source["param_groups"]):
            raise ValueError("Bad split snapshot")
        moments["state"].update(frame["state"])
        moments["param_groups"] = frame["param_groups"]
    del source, part, frame
    saved = round_trip(split)
    saved["opt"] = moments
    del moments, split
    gc.collect()
    if not full_match(saved, state(1)):
        raise ValueError("Bad split snapshot")
    advance(net, opt, schedule[1])
    expected = identity(net)
    # Capture the uninterrupted model and RNGs before loading the split.
    # Its AdamW buffers are independent of the in-place parameter copy.
    uninterrupted = state(2)
    moments = uninterrupted.pop("opt")
    reference = host_copy(uninterrupted)
    opt.zero_grad(set_to_none=True)
    net.load_state_dict(saved.pop("net"))
    del uninterrupted
    opt.state.clear()
    # Serialization can leave references to the old moments in cycles.
    # Collect before loading the saved moments and again before rollback.
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    opt.load_state_dict(saved["opt"])
    torch.set_rng_state(saved["cpu"])
    if device == "cuda":
        torch.cuda.set_rng_state(saved["gpu"])
    cursor = saved["cursor"]
    del saved
    gc.collect()
    # The optimizer now owns the decoded first-step buffers. Only then
    # transfer the independent second-step reference to host memory.
    reference["opt"] = host_copy(moments)
    del moments
    gc.collect()
    advance(net, opt, schedule[cursor])
    if not full_match(state(cursor+1), reference):
        raise ValueError("Restart mismatch")
    opt.zero_grad(set_to_none=True)
    opt.state.clear()
    return dict(split=cursor, step=cursor+1, model=expected)


def restore(net, state, design, current, device, *, independent=False):
    offset = 0 if design["branch"] == "continue" else 768
    if (state["cursor"] != current or state["next_example"] != current*8
            or state["design"] != design or state["taught"] != (offset == 0)
            or len(state["opt"]["state"]) != len(list(net.parameters()))
            or any(int(v["step"]) != current-offset for v in state["opt"]["state"].values())):
        raise ValueError("Bad checkpoint cursor or design")
    net.load_state_dict(state["net"])
    net.taught = state["taught"]
    opt = optimizer(net)
    # Same-device loads may alias AdamW tensors. Keep the decoded reference
    # independent until the complete optimizer, model and RNG comparison.
    opt.load_state_dict(deepcopy(state["opt"]) if independent else state["opt"])
    torch.set_rng_state(state["cpu"])
    if device == "cuda":
        torch.cuda.set_rng_state(state["gpu"])
    if (identity(net) != state["model"] or not full_match(state["opt"], opt.state_dict())
            or not torch.equal(torch.get_rng_state(), state["cpu"])
            or device == "cuda" and not torch.equal(torch.cuda.get_rng_state(), state["gpu"])):
        raise ValueError("Failed state restore")
    return opt


def measure(net, val, fixed, device):
    net.eval()
    net.zero_grad(set_to_none=True)
    pin = identity(net)
    row = observe(net, val, device)
    first, strict = readout(net, val, device)
    row.update(model=pin, fit=sum(practice_fit(net, fixed)), taught=net.taught,
               trace=first, trace_groups=strict)
    if identity(net) != pin:
        raise ValueError("Evaluation changed model")
    return row


def run(branch, parent, pin, history, source, dest, output, previous=(), repeat_parent=False,
        device_rollback=False):
    if device_rollback and not repeat_parent:
        raise ValueError("Device rollback requires a second verified frame")
    device = "cuda"
    start = clock(device)
    if file_sha256(parent) != pin:
        raise ValueError("Wrong pair")
    if pin == PIN and previous:
        raise ValueError("Unexpected predecessor")
    runs, verified = chain([] if pin == PIN else [*previous, parent])
    prior, = [r for r in runs if r["branch"] == branch]
    old = checked_history(history, prior)
    head = {k: v for k, v in prior.items() if k not in ("rows", "milestones", "receipt")}
    if verified != pin or str(torch.__version__) != head["torch"]:
        raise ValueError("Wrong previous history")
    receipt = prior["receipt"]
    state = read_parent(source, receipt, last=not repeat_parent)
    cursor = receipt["cursor"]
    steps = next_steps(cursor)
    ids = order(SEED, False, steps[-1]//96)
    if repeat_parent:
        # Share Python integers across epochs while preserving the list and its digest.
        vocabulary = tuple(range(768))
        ids = [vocabulary[i] for i in ids]
    groups = panels()
    val = groups["validation"]
    entries = [g["original"] for g in groups["practice"]]
    original, = [r for r in json.loads(PRIOR.read_bytes())["runs"] if r["branch"] == branch]
    if (digest(ids[:cursor*8]) != head["order"] or state["model"] != old["model"]
            or digest([asdict(entries[i]) for i in ids[:6144]]) != original["practice"]
            or digest([{k: asdict(v) for k, v in g.items()} for g in val]) != original["validation"]):
        raise ValueError("Changed practice, order, model or validation")
    bank = batch(entries, device)
    fixed = [minibatch(bank, ids, i) for i in range(96)]
    net = Learner(True).to(device)
    opt = restore(net, state, head, cursor, device)
    del state
    if repeat_parent:
        gc.collect()
    restored = clock(device)
    anchor = measure(net, val, fixed, device)
    if any(old[k] != v for k, v in anchor.items()):
        raise ValueError("Endpoint replay mismatch")
    checked = clock(device)
    probe = [minibatch(bank, ids, cursor+j) for j in range(2)]
    if repeat_parent:
        split = check_split(net, opt, probe, device)
        gc.collect()
        torch.cuda.empty_cache()
        rollback = read_parent(source, receipt, last=True, original_devices=device_rollback)
        opt = restore(net, rollback, head, cursor, device, independent=device_rollback)
        del rollback
        gc.collect()
        if device_rollback:
            torch.cuda.empty_cache()
    else:
        split = restart(net, opt, probe, device)
    del probe
    if identity(net) != old["model"] or (split["split"], split["step"]) != (1, 2):
        raise ValueError("Bad split")
    ready = clock(device)
    info = dict(branch=branch, parent=pin, model=old["model"], checkpoint=receipt["sha256"],
                seed=SEED, order=digest(ids), schedule=list(steps), torch=head["torch"],
                split=split, restore_s=restored-start, check_s=checked-restored, split_s=ready-checked,
                train_tokens=(steps[-1]-cursor)*800)
    print(json.dumps(info), file=output, flush=True)
    trained = 0.
    for step in steps:
        begin = clock(device)
        events = []
        for offset in range(cursor, step, 96):
            block = [minibatch(bank, ids, j) for j in range(offset, offset+96)]
            events.extend(train(net, opt, b) for b in block)
        trained += clock(device)-begin
        row = measure(net, val, fixed, device)
        row.update(step=step, train_s=trained, elapsed=clock(device)-start,
                   practice=torch.stack(events).mean(0).tolist(), peak=torch.cuda.max_memory_allocated())
        print(json.dumps(row, allow_nan=False, separators=(",", ":")), file=output, flush=True)
        print(branch, step, "fit", row["fit"], "original", sum(row["correct"]), "strict",
              sum(row["groups"]), "location", row["trace_groups"], "elapsed", round(row["elapsed"], 2), flush=True)
        cursor = step
    return write_state(net, opt, cursor, info, device, dest)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("branch", choices=("continue", "full_ft"))
    p.add_argument("parent", type=Path)
    p.add_argument("pin")
    p.add_argument("history", type=Path)
    p.add_argument("--previous", type=Path, nargs="+", default=[])
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--repeat-parent", action="store_true",
                   help="Read two identical consecutive parent frames to reduce split-check RAM")
    p.add_argument("--device-rollback", action="store_true",
                   help="Decode only the second verified frame on the original devices")
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    if torch.cuda.device_count() != 1:
        raise ValueError("Expected one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.035)
    torch.cuda.reset_peak_memory_stats()
    with a.out.open("x") as stream, open(a.source_fd, "rb") as src, open(a.checkpoint_fd, "wb") as dest:
        receipt = run(a.branch, a.parent, a.pin, a.history, src, dest, stream, a.previous,
                      a.repeat_parent, a.device_rollback)
    with a.out.with_suffix(".receipt.json").open("x") as f:
        print(json.dumps(receipt, allow_nan=False), file=f)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
