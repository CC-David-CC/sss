"""A single measured E6 training interval. An external owner supplies the allocation.

Only a fully replayed saved interval can be the parent of another. The controls,
training order and model code stay fixed across direct, field and staged runs.
"""

import argparse
from collections import Counter
from contextlib import contextmanager
import gc
import json
from math import isfinite
import os
from pathlib import Path
import resource
import time

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.diagnose import edit_scores, need, probes
from sss.suites.ascii_school.learned.ledger import put, regular, sha, stable
from sss.suites.ascii_school.learned.segments import (
    END, SHARED, STRIDE, admitted_cost, identify, parent_at, protocol,
)
from sss.suites.ascii_school.learned.sizes import BATCH, SEEDS, WIDTHS
from sss.suites.ascii_school.reader_substeps import panels
from ..dnpa_probe import identity
from ..reader_ba_long import restore
from ..reader_compose import take
from ..reader_substeps import verify_step
from ..reader_substeps_compare import advance
from ..reader_substeps_eval import prepare_tests, probe
from ..structured_horizon import snapshot, store
from ..structured_smoke import clock
from .replay import PARENTS, TOKENIZER, capture, check_grant, paired_edits, source_digest, verify_frozen
from .size_pilot import check_capacity, initialize, pilot_plan, prepare
from .train import leased


def read_seal(path, expected):
    """Read a fixed named receipt only, independent from its contents."""
    need(path.name == "complete.json" and path.parent.resolve() == path.parent.absolute()
         and sha(expected), "Use an exact receipt and digest")
    data = json.loads(stable(path, expected))
    need(data["status"] == "COMPLETE" and path.parent.name == data["run_id"] == digest(data["identity"]),
         "Mismatched published run")
    return data


def checked_file(path, expected):
    before = regular(path)
    need(sha(expected) and file_sha256(path) == expected and regular(path) == before,
         "Changing or damaged file")
    return before


def verified_pilot(path, pin, controls):
    meta = read_seal(path, pin)
    need(meta["summary"]["file"] == "private.json", "Pilot summary reference")
    pilot = json.loads(stable(path.parent/"private.json", meta["summary"]["sha256"]))
    record, config, sample = pilot_plan(controls["profile"], pilot["seed"], controls["code"],
                                        controls["recompute"])
    need(meta["identity"] == record and meta["code"] == controls["code"]
         and pilot["control"] == config and pilot["order"] == digest(sample)
         and meta["step"] == pilot["updates"] and meta["save"] == pilot["receipt"],
         "Unmatched cost reference")
    cost = admitted_cost(pilot, controls)
    checked_file(path.parent/"pilot-only.pt", pilot["receipt"])
    stable(path, pin)
    return cost


def artifact(path, meta):
    """The terminal receipt points only into its own sealed attempt."""
    root = path.parent
    name = meta["attempt"]
    need(name.startswith("attempt-") and name[8:].isdigit(), "Unexpected child path")
    folder = root/name
    need(not folder.is_symlink() and folder.is_dir() and folder.resolve().parent == root.resolve(),
         "Missing attempt")
    return folder/"reader.pt"


def released(root, record):
    files = sorted(root.glob("lease-*.json"))
    need(files and all(f.name == f"lease-{i:06d}.json" for i, f in enumerate(files)),
         "Unknown writer")
    tail = files[-1]
    before = regular(tail)
    event = json.loads(tail.read_bytes())
    need(before == regular(tail) and event["status"] == "RELEASED"
         and event["run_id"] == record["run_id"] and event["record"] == record["identity"]
         and event["owner"] == record["owner"] and event["allocation"] == record["allocation"]
         and event["code"] == record["code"], "Active or different writer")
    return digest(event)


def complete(path, pin, key=None):
    item = read_seal(path, pin)
    need(item["identity"]["experiment"] == "E6-reader" and item["code"] == item["config"]["code"]
         and item["segment"]["protocol"] == digest(item["config"]) and item["config"]["pilot"] is False
         and item["step"] == item["optimizer_step"] == item["segment"]["end"]
         and item["identity"]["order"] == item["segment"]["order"]
         and item["tokenizer"] == digest(TOKENIZER) and (key is None or item["identity"] == key),
         "Not a sealed training block")
    terminal = released(path.parent, item)
    save = artifact(path, item)
    checked_file(save, item["checkpoint"])
    stable(save.parent/"measurements.json", item["observations"])
    stable(path, pin)
    need(released(path.parent, item) == terminal, "Changed writer")
    return item


def restore_reader(path, expected, reader, optimizer, controls, part, device, fingerprint):
    before = checked_file(path, expected)
    state = torch.load(path, weights_only=True, map_location="cpu")
    need(regular(path) == before and state["cursor"] == part["end"]
         and state["design"] == controls and state["run"]["segment"] == part
         and state["model"] == fingerprint == state["run"]["rows"][-1]["model"],
         "REPLAY_MISMATCH in reader state")
    restore(reader, optimizer, state, device)
    verify_step(reader, optimizer, part["end"])
    return state["run"]["rows"][-1], (state["cpu"], state["gpu"])


def admission(grant, rid, controls, cost, root, free, total):
    """Require a specific reviewed training grant even after a successful cost pilot."""
    size = controls["profile"]
    check_capacity(size, grant, free, total)
    window = grant["max_interval_s"]
    need(type(window) in (float, int) and isfinite(window) and window > 0
         and grant["until"]-grant["start"] >= window
         and grant["purpose"] == "E6-reader" and grant["run_id"] == rid
         and grant["profile"] == size and grant["code"] == controls["code"]
         and grant["pipeline_checked"] is True and grant["pilot_only"] is False
         and grant["max_parameters"] >= controls["geometry"]["parameters"]
         and root.is_dir() and not root.is_symlink()
         and root.stat().st_dev == Path(grant["volume"]).stat().st_dev,
         "No matching training authorization")
    need(min(free-grant["reserve_gpu"], total*grant["fraction"]) >= cost["measured_reserved_B"]
         and grant["staging"] >= 2*cost["pilot_save_B"] + 64_000_000
         and grant["host_allowance_B"] >= cost["measured_host_peak_B"],
         "Need space for measured peaks and staging")


def step_input(banks, program, index, device):
    t, ids = program[index]
    need(len(ids) == BATCH, "Batch drift")
    data = take(banks[t], torch.tensor(ids, dtype=torch.long))
    return t, tuple(x.to(device) if x is not None else None for x in data)


def advance_block(reader, optimizer, banks, program, part, device, recompute, guard, progress):
    """Measure only the identified training interval. No evaluation input is accepted."""
    start, end = part["start"], part["end"]
    need(0 <= start < end <= END and digest(program[start:end]) == part["units"],
         "Changed training interval")
    totals, seen, seconds = None, 0, 0.
    for j in range(start, end, 32):
        guard()
        begin = clock(device)
        items = []
        for i in range(j, min(j+32, end)):
            item = step_input(banks, program, i, device)
            need(item[0] == part["task"], "Unexpected training type")
            items.append(advance(reader, optimizer, item, recompute=recompute))
        values = torch.stack(items).double().sum(0)
        need(bool(values.isfinite().all()), "Numerical failure")
        totals = totals+values if seen else values
        seen += len(items)
        seconds += clock(device)-begin
        if seen % 256 == 0:
            progress(start+seen)
    need(seen == end-start, "Partial interval")
    verify_step(reader, optimizer, end)
    return dict(updates=seen, examples=seen*BATCH, train_s=seconds,
                mean=(totals/seen).tolist(), task=part["task"])


def save_reader(directory, reader, optimizer, controls, part, losses, tests, device):
    row = dict(step=part["end"], model=identity(reader), train=losses, scores=tests)
    report = dict(segment=part, rows=[row])
    state = snapshot(reader, optimizer, controls, report, device)
    return store(directory/"reader.pt", state, mutable=False), row


@contextmanager
def count_forwards(reader, guard):
    """Report synchronized evaluation forwards and input rows separately from requests."""
    total = Counter()

    def observe(_net, args):
        if total["forwards"] % 64 == 0:
            guard()
        total["forwards"] += 1
        total["rows"] += len(args[0])

    handle = reader.register_forward_pre_hook(observe)
    try:
        yield total
    finally:
        handle.remove()


def evaluate(reader, data, part, device, guard, expected=None):
    # Only the historical E1 endpoints and the field parent need a full native census.
    if part["end"] != END and not (part["end"] == 36864 and part["arm"] in ("direct", "staged")):
        need(expected is None, "Extra observation at an unregistered endpoint")
        return None, {}
    guard()
    with count_forwards(reader, guard) as calls:
        if expected is None:
            result = probe(reader, prepare_tests(data), device, True)
        else:
            result = dict(census=capture(reader, data, device, expected))
            if part["arm"] != "p4_fields":
                pairs, rejected = probes()
                edits = paired_edits(reader, device, pairs)
                result["interventions"] = dict(bank=digest(pairs), outputs=edits, rejected=rejected,
                                               table=edit_scores(pairs, edits))
    return result, dict(calls)


def train(directory, controls, record, part, streams, parent, source, guard, progress, device="cuda"):
    start = clock(device)
    profile, seed = controls["profile"], controls["reader_seed"]
    banks, _ = prepare(controls)
    data = panels()
    reader, opt = initialize(profile, seed, device)
    initial = identity(reader)
    if parent is not None:
        need(parent["initial"] == initial and parent["config"] == controls, "Different initialization")
        saved, _ = restore_reader(artifact(source, parent), parent["checkpoint"], reader, opt,
                                  controls, parent["segment"], device, parent["model"])
        if saved["scores"] is not None:
            # Verify the same native scores before continuing from the 36,864 endpoint.
            with count_forwards(reader, guard) as boundary:
                actual = probe(reader, prepare_tests(data), device, True)
            need(actual == saved["scores"], "REPLAY_MISMATCH in pre-training probe")
            del actual
        else:
            boundary = {}
        del saved
    else:
        need(part["start"] == 0 and not opt.state, "No verified prefix")
        boundary = {}
    guard()
    ready = clock(device)
    result = advance_block(reader, opt, banks, streams[part["arm"]], part, device,
                           controls["recompute"], guard, progress)
    progress(part["end"])
    done = clock(device)
    guard()
    trained_peak = torch.cuda.max_memory_allocated() if device == "cuda" else None
    fingerprint = identity(reader)
    reader.eval().requires_grad_(False)
    rng = (torch.get_rng_state(), torch.cuda.get_rng_state() if device == "cuda" else None)
    scores, first = evaluate(reader, data, part, device, guard)
    verify_frozen(reader, fingerprint, rng, device)
    probed = clock(device)
    guard()
    pin, row = save_reader(directory, reader, opt, controls, part, result, scores, device)
    del reader, opt, banks
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
    saved_at = clock(device)
    guard()
    rebuilt, state = initialize(profile, seed, device)
    replay, rng = restore_reader(directory/"reader.pt", pin, rebuilt, state, controls, part,
                                 device, fingerprint)
    need(replay == row, "REPLAY_MISMATCH in saved panel")
    rebuilt.eval().requires_grad_(False)
    restored = clock(device)
    guard()
    evidence, second = evaluate(rebuilt, data, part, device, guard, scores)
    verify_frozen(rebuilt, fingerprint, rng, device)
    finish = clock(device)
    guard()
    on_gpu = device == "cuda"
    cost = dict(setup_restore_s=ready-start, update_window_s=done-ready, train_s=result["train_s"],
                evaluation_s=probed-done, save_s=saved_at-probed, load_s=restored-saved_at,
                repeated_evaluation_s=finish-restored, elapsed_s=finish-start,
                evaluation_work=dict(boundary=dict(boundary), first=first, replay=second),
                host_peak_B=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
                through_training_peak_B=trained_peak,
                peak_B=torch.cuda.max_memory_allocated() if on_gpu else None,
                reserved_B=torch.cuda.max_memory_reserved() if on_gpu else None,
                checkpoint_B=(directory/"reader.pt").stat().st_size)
    evidence_pin = put(directory/"measurements.json", dict(record=record, row=row, evidence=evidence, cost=cost))
    return dict(step=part["end"], optimizer_step=part["end"], model=fingerprint,
                initial=initial, checkpoint=pin, cost=cost, observations=evidence_pin)


def run(args):
    code = source_digest()
    parent = receipt = None
    need((args.parent is None) == (args.parent_pin is None) == (parent_at(args.arm, args.end) is None),
         "Require a sealed exact predecessor")
    controls, streams = protocol(json.loads(PARENTS.read_bytes()), args.profile, args.seed, code,
                                 str(torch.__version__), args.device_name, args.recompute)
    if args.parent:
        # Inspect only the sidecar. Verify the large bytes under the active grant.
        receipt = read_seal(args.parent, args.parent_pin)
        released(args.parent.parent, receipt)
    record, part = identify(controls, streams, args.arm, args.end, receipt)
    rid = digest(record)
    print("identity", rid, code, json.dumps(record), flush=True)
    if args.inspect:
        return
    root = args.root
    need(args.grant and root and args.pilot and sha(args.pilot_pin), "Missing pilot or allocation")
    grant = json.loads(args.grant.read_bytes())
    check_grant(grant, rid)
    need(grant["pilot_receipt"] == args.pilot_pin and grant["parent_receipt"] == args.parent_pin
         and grant["code"] == code and grant["purpose"] == "E6-reader"
         and grant["max_steps"] == STRIDE and grant["step"] == args.end
         and not root.is_symlink() and root.is_dir() and root.stat().st_mode & 0o077 == 0,
         "Wrong grant or root")
    path = root/rid/"complete.json"
    if path.exists():
        prior = complete(path, file_sha256(path), key=record)
        need(prior["segment"] == part and prior["config"] == controls, "Conflicting previous run")
        print("already complete", rid)
        return
    cost = verified_pilot(args.pilot, args.pilot_pin, controls)
    check_grant(grant, rid)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    need(torch.cuda.device_count() == 1 and torch.cuda.get_device_name() == args.device_name,
         "Missing assigned device")
    admission(grant, rid, controls, cost, root, *torch.cuda.mem_get_info())
    torch.cuda.set_per_process_memory_fraction(grant["fraction"])
    began = time.monotonic()

    def guard():
        check_grant(grant, rid, gpu=True)
        need(time.monotonic()-began < grant["max_interval_s"], "Time limit")
        need(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024 <= grant["host_allowance_B"],
             "Host allowance exceeded")
        need(json.loads(args.grant.read_bytes()) == grant, "Lease changed")

    guard()
    with leased(root, record, grant, code, args.closed_previous) as folder:
        need(not path.exists(), "Completed while acquiring lease")
        if args.parent:
            parent = complete(args.parent, args.parent_pin)
            need(parent == receipt, "Parent changed")
        name = f"attempt-{time.time_ns()}"
        attempt = folder/name
        attempt.mkdir(mode=0o700)
        meta = dict(run_id=rid, identity=record, segment=part, config=controls, code=code,
                    attempt=name, owner=grant["owner"], allocation=grant["allocation"],
                    parent_receipt=args.parent_pin, pilot_receipt=args.pilot_pin, cost_estimate=cost,
                    tokenizer=digest(TOKENIZER), started=time.time())
        put(attempt/"running.json", dict(meta, status="RUNNING", step=part["start"],
                                        next_action="Train through allocated block"))
        position = part["start"]

        def progress(n):
            nonlocal position
            if n > position:
                put(attempt/f"step-{n}.json", dict(step=n, status="PROVISIONAL", time=time.time()))
                position = n

        try:
            guard()
            result = train(attempt, controls, record, part, streams, parent, args.parent, guard, progress)
            guard()
            if parent:
                complete(args.parent, args.parent_pin)
            need(code == source_digest(), "Changed source during training")
            checked_file(attempt/"reader.pt", result["checkpoint"])
            stable(attempt/"measurements.json", result["observations"])
            guard()
            pin = put(path, dict(meta, **result, status="COMPLETE", ended=time.time(),
                                 summary=f"{name}/measurements.json", last_verified=result["checkpoint"],
                                 next_action="Review before a separate allocation"))
            print("verified", rid, pin, flush=True)
        except BaseException as exc:
            if not path.exists():
                put(attempt/"interrupted.json", dict(status="INTERRUPTED", reason=type(exc).__name__,
                    step=position, last_verified=args.parent_pin, time=time.time(),
                    next_action="Reconcile the lease and restore only the sealed predecessor"))
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", choices=tuple(WIDTHS))
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("arm", choices=[SHARED, "p4_fields", "direct", "staged"])
    p.add_argument("end", type=int)
    p.add_argument("--device-name", required=True, help="Exact name on the allocated accelerator")
    p.add_argument("--recompute", action="store_true")
    p.add_argument("--inspect", action="store_true")
    p.add_argument("--parent", type=Path)
    p.add_argument("--parent-pin")
    p.add_argument("--pilot", type=Path)
    p.add_argument("--pilot-pin")
    p.add_argument("--root", type=Path)
    p.add_argument("--grant", type=Path)
    p.add_argument("--closed-previous")
    run(p.parse_args())


if __name__ == "__main__":
    main()
