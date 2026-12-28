"""Replay the original first composition block in memory, with no checkpoint sink."""

import argparse
import gc
import json
import os
from pathlib import Path
import sys

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.reader_switch_early import (
    END, OFFSETS, PLAN, START, SUBSET, endpoints, subset,
)
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_ba_long import require, restore
from .reader_compose import encode, take
from .reader_key_replay import sealed
from .reader_ordered import update
from .reader_substeps import PIN, initialized, verify_step
from .reader_substeps_eval import prepare_tests, probe
from .reader_substeps_fields import field_bank, read_frame
from .reader_switch_probe import observe, prepare_sample
from .structured_continuation import check_split
from .structured_horizon import snapshot
from .structured_smoke import clock


def read(stream, report, length):
    state = read_frame(stream, report["sha256"], length, report, False)
    require(stream.read(1) == b"", "Trailing checkpoint bytes")
    return state


def check_state(net, opt, device, state):
    verify_step(net, opt, state["cursor"])
    actual = snapshot(net, opt, state["design"], state["run"], device)
    require(full_match(actual, state), "Different model, optimizer or RNG")


def restart_from_parent(net, opt, batches, device, parent):
    """Check the identical two updates without holding four full serialized snapshots."""
    def advance(model, optimizer, batch):
        return update(model, optimizer, batch, "both")

    start = parent["cursor"]
    proof = check_split(net, opt, batches, device, advance=advance)
    require((proof["split"], proof["step"]) == (1, 2), "Unexpected restart cursor")
    gc.collect()
    restore(net, opt, parent, device)
    check_state(net, opt, device, parent)
    return dict(proof, split=start+1, step=start+2)


def repeat(net, opt, bank, indices, sample, device, start, offsets, proof):
    """Keep one uninterrupted sequence of measured updates. Pause only for probes."""
    require(offsets[0] == 0 and len(indices) == offsets[-1] >= 2
            and list(offsets) == sorted(set(offsets)), "Wrong probe order")
    rows, previous, events = [], {}, []
    trained, cursor = 0., 0
    for offset in offsets:
        mark = clock(device)
        for i in range(cursor, offset):
            events.append(update(net, opt, take(bank, indices[i]), "both"))
            if i == 1:
                verify_step(net, opt, start+2)
                require(identity(net) == proof["model"], "Measured split drift")
        if offset:
            trained += clock(device)-mark
        mark = clock(device)
        verify_step(net, opt, start+offset)
        pin, scores, previous = observe(net, opt, sample, device, previous)
        rows.append(dict(step=start+offset, offset=offset, model=pin, scores=scores,
                         train_s=trained, probe_s=clock(device)-mark))
        cursor = offset
    return rows, torch.stack(events).mean(0).tolist()


def replay(root, seed, parent_folder, child_folder, source, reference):
    device = "cuda"
    begin = clock(device)
    old, new, order = endpoints(root, seed)
    parent, length = sealed(parent_folder, old)
    child, expected_size = sealed(child_folder, new)
    cfg = child["design"]
    data = panels()
    one, two = training(data, True), training(data, False, OMIT)
    fields = field_bank(one)
    require(cfg["panels"] == PIN == digest(data) and cfg["torch"] == str(torch.__version__)
            and torch.get_default_dtype() == torch.float32 and cfg["fields"] == digest(
                [fields[i].tolist() for i in (0, 2)])
            and cfg["practice"] == digest([r.inputs() for r in one])
            and cfg["composition"] == digest([r.inputs() for r in two])
            and len(two) == 2304 and all(r.ops != OMIT for r in two), "Different practice or stack")
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == 30451712,
            "Different reader initialization")
    bank = encode(two, device)
    indices = torch.tensor([b for _, b in order], device=device)[START:]
    tests = prepare_tests(data)
    sample = prepare_sample(subset(data))
    ready = clock(device)

    state = read(source, parent, length)
    restore(net, opt, state, device)
    restored = clock(device)
    boundary = probe(net, tests, device, True)
    require(boundary == parent["rows"][-1]["scores"] == child["boundary"], "Boundary replay changed")
    checked = clock(device)
    print("Verified boundary", seed, START, file=sys.stderr, flush=True)
    proof = restart_from_parent(net, opt, [take(bank, i) for i in indices[:2]], device, state)
    require(proof == cfg["restart"], "Split reference changed")
    del state
    gc.collect()
    print("Verified split and rollback", seed, START+2, file=sys.stderr, flush=True)
    rolled_back = clock(device)

    rows, interval = repeat(net, opt, bank, indices, sample, device, START, OFFSETS, proof)
    final = child["rows"][-1]
    require(rows[0]["model"] == parent["rows"][-1]["model"] and rows[-1]["model"] == final["model"]
            and rows[-1]["step"] == END and interval == final["interval"], "Trajectory drift")
    trained = clock(device)
    scores = probe(net, tests, device, True)
    require(scores == final["scores"], "Endpoint assessment changed")
    assessed = clock(device)
    check_state(net, opt, device, read(reference, child, expected_size))
    timing = dict(setup=ready-begin, restore=restored-ready, boundary=checked-restored,
                  split=rolled_back-checked, training=rows[-1]["train_s"],
                  extra=sum(r["probe_s"] for r in rows), final=assessed-trained,
                  verify=clock(device)-assessed)
    return dict(seed=seed, start=START, plan=PLAN, parent=parent["sha256"], child=child["sha256"],
                panels=PIN, subset=SUBSET, order=cfg["order"], restart=proof, rows=rows,
                timing=timing, elapsed=clock(device)-begin, peak=torch.cuda.max_memory_allocated())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("parent", type=Path)
    cli.add_argument("child", type=Path)
    cli.add_argument("--source-fd", type=int, required=True)
    cli.add_argument("--reference-fd", type=int, required=True)
    args = cli.parse_args()
    require(min(args.source_fd, args.reference_fd) >= 3 and args.source_fd != args.reference_fd
            and torch.cuda.device_count() == 1, "Require paired input streams and one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    with os.fdopen(args.source_fd, "rb") as source, os.fdopen(args.reference_fd, "rb") as ref:
        report = replay(args.root, args.seed, args.parent, args.child, source, ref)
    print(json.dumps(report, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
