"""Replay withdrawal and keep the identical lesson on a separate exact restore."""

import argparse
import gc
from hashlib import file_digest
import json
import os
from pathlib import Path
import sys

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import (
    ASSISTED, METRICS, SEEDS, SPLITS, START, WITHDRAW, assigned, source,
)
from sss.suites.ascii_school.reader_signal import coincidences
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_keep import (
    CUT, GATES, PLAN, SIDES, TIMES, application, check_branch, check_histories, check_pair,
    histories, observation, read, replay,
)
from tools.residual.reader_rehearse import anchor, check, controls, interval, read_arm
from tools.residual.reader_rehearse_join import N
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_compose import encode, take
from .reader_prevention import records
from .reader_rehearse_probe import observe
from .reader_rehearse_state import LIMIT, metadata
from .reader_rehearse_update import advance, restart
from .reader_substeps import initialized, verify_step
from .reader_sustain import inputs
from .reader_sustain_probe import aligned
from .reader_switch_early import check_state
from .reader_switch_probe import prepare_sample
from .structured_smoke import clock


def state_from(fd, pins, name, receipt, t):
    """Read from the guarded descriptor without changing any model."""
    step = START+t
    require(t in ASSISTED and receipt["offset"] == t
            and os.fstat(fd).st_size == receipt["size"] and 0 < receipt["size"] < LIMIT,
            "Different checkpoint")
    with os.fdopen(fd, "rb", closefd=False) as stream:
        stream.seek(0)
        require(file_digest(stream, "sha256").hexdigest() == receipt["sha256"], "Changed checkpoint")
        stream.seek(0)
        state = torch.load(stream, weights_only=True, map_location="cpu")
    require(state["cursor"] == step and state["model"] == receipt["model"]
            and state["run"] == dict(rows=[dict(step=step, model=receipt["model"])])
            and state["design"] == metadata(pins, name, t), "Wrong reader or state")
    return state


def collect(flags, t, grid):
    for p in SPLITS:
        for m in METRICS:
            v = flags[p][m]
            require(v.dtype == torch.bool and v.shape == (N,), "Bad membership")
            grid[t, p, m] = bytes(v.tolist())


def cycle(net, opt, bank, ids, fields, action, sample, fit, device, proof, overlaps,
          old, original, *, schedule=TIMES):
    """The composition clock continues. The field index restarts at zero."""
    prior, grid, rows, intervals, prefix, models = {}, {}, [], [], [], []
    train_s, prev = 0., 0
    for j, t in enumerate(schedule):
        tick = t-WITHDRAW
        if tick:
            mark = clock(device)
            events = []
            for i in range(prev, tick):
                events.append(advance(net, opt, take(bank, ids[i]), fields, action, i+1))
                if i < 16:
                    models.append(identity(net))
                    if i == 1:
                        require(models[-1] == proof["model"], "Changed split")
            updates = records(events)
            del events
            for i, event in enumerate(updates, prev):
                require(all(event[k] == v for k, v in overlaps[i].items()), "Wrong composition draw")
                if i < 16:
                    prefix.append(event)
            intervals.append(interval(updates, prev, tick, action))
            train_s += clock(device)-mark
            if action == "sham":
                replay(updates, WITHDRAW+prev, t, old["intervals"][CUT+j-1])
        mark = clock(device)
        verify_step(net, opt, START+t)
        stats, prior, flags = observe(net, opt, sample, fit, device, prior, t)
        row = dict(**stats, step=START+t, offset=t, train_s=train_s)
        collect(flags, t, grid)
        rows.append(dict(row, probe_s=clock(device)-mark))
        if not tick or action == "sham":
            require(observation(row) == observation(old["rows"][CUT+j], boundary=not tick),
                    "Reading diverged")
            require(all(grid[t, p, m] == original[t, p, m] for p in SPLITS for m in METRICS),
                    "Changed membership")
        prev = tick
        print("Verified reading", action, t, file=sys.stderr, flush=True)
    return dict(rows=rows, intervals=intervals, prefix=prefix, prefix_models=models), grid


def inputs_and_reference(root, seed, data, prior_root=None):
    """Only the pinned historical inputs may live outside the current report tree."""
    previous = root if prior_root is None else prior_root
    lesson = source(previous, seed, data)
    base = anchor(previous, lesson[0])
    report = read(root/f"rehearse-{seed}.json")
    return lesson, base, check(report, lesson[0], base, controls(data))


def run(root, seed, wave, prior_file, first, last, *, prior_root=None):
    device = "cuda"
    begin = clock(device)
    for suffix, pin in (("", PLAN), ("-GATES", GATES)):
        require(file_sha256(root.parents[1]/f"SUBSTEPS-KEEP{suffix}.md") == pin, "Changed protocol")
    name = assigned(seed, wave)
    data = panels()
    lesson, base, reference = inputs_and_reference(root, seed, data, prior_root)
    pins, _, child, cases, batches, banks = lesson
    del lesson
    arm_name, old, original = read_arm(prior_file, pins, base)
    require(arm_name == name and old == reference["arms"][name]
            and tuple(s["offset"] for s in old["snapshots"]) == ASSISTED, "Wrong rehearsal arm")
    cfg = child["design"]
    require(cfg["torch"] == str(torch.__version__) and torch.get_default_dtype() == torch.float32,
            "Different execution stack")
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"] and sum(p.numel() for p in net.parameters()) == 30451712,
            "Wrong initial reader")
    tail = batches[WITHDRAW:]
    require(len(tail) == 3072, "Missing updates")
    overlaps = [coincidences([cases[i] for i in indices]) for indices in tail]
    ids = torch.tensor(tail, device=device)
    bank = encode(cases, device)
    fields = inputs(banks, pins, name, device)
    fit = encode(cases[:288], "cpu")
    sample = {p: (m, aligned(m[-1])) for p, m in prepare_sample(subset(data)).items()}
    del data, cases, batches, banks, base, tail
    gc.collect()
    start, end = old["snapshots"]
    pair = dict(wave=wave, field=pins["fields"]["swap" if name == "swap" else "target"],
                parent=start["sha256"], setup_s=clock(device)-begin)
    grids = {}
    for side in SIDES:
        action = application(name, side)
        mark = clock(device)
        state = state_from(first, pins, name, start, ASSISTED[0])
        restore(net, opt, state, device)
        check_state(net, opt, device, state)
        ready = clock(device)
        proof = restart(net, opt, bank, ids, fields, action, device, state)
        del state
        gc.collect()
        split = clock(device)
        print("Verified boundary and split", name, side, file=sys.stderr, flush=True)
        branch, grids[side] = cycle(net, opt, bank, ids, fields, action, sample, fit, device,
                                    proof, overlaps, old, original)
        before = clock(device)
        verified = None
        if action == "sham":
            # Compare the live reader against the file. Never overwrite it for this check.
            check_state(net, opt, device, state_from(last, pins, name, end, ASSISTED[-1]))
            verified = end["sha256"]
        branch.update(verified_final=verified, restart=proof, restore_s=ready-mark,
                      split_s=split-ready, verify_s=clock(device)-before, elapsed=clock(device)-mark)
        check_branch(branch, action, old)
        pair[side] = branch
        print("Checked branch", name, side, file=sys.stderr, flush=True)
    reduced = histories(name, grids)
    check_histories(dict(arms={name: pair}, **reduced), reference, (name,))
    pair.update(peak=torch.cuda.max_memory_allocated(), elapsed=clock(device)-begin)
    check_pair(name, pair, reference)
    return dict(name=name, pair=pair, reference=digest(reference), **reduced)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("wave", type=int, choices=range(3))
    cli.add_argument("prior_file", type=Path)
    cli.add_argument("--prior-root", type=Path, help="Separate pinned REHEARSE input tree")
    cli.add_argument("--boundary-fd", type=int, required=True)
    cli.add_argument("--final-fd", type=int, required=True)
    args = cli.parse_args()
    require(args.boundary_fd >= 3 and args.final_fd >= 3 and not os.path.samestat(
        os.fstat(args.boundary_fd), os.fstat(args.final_fd)), "Expected separate checkpoint descriptors")
    require(torch.cuda.device_count() == 1 and torch.cuda.get_device_name(0) == "Tesla P4",
            "Changed accelerator")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    result = run(args.root, args.seed, args.wave, args.prior_file, args.boundary_fd,
                 args.final_fd, prior_root=args.prior_root)
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))
