"""Frozen reader diagnostic separating second-key access from the operation."""

import argparse
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_operation import (
    CONDITIONS, FIRST, KEY, OP, PLAN, operation_mask, schedule, summarize,
)
from sss.suites.ascii_school.reader_route_exchange import donors
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_substeps_row_recovery import manifest
from sss.suites.ascii_school.structured_teaching import STOP
from tools.residual.reader_operation import baseline, verified
from .dnpa_probe import identity
from .reader_ba_long import require
from .reader_compose_eval import evaluate, prepare, score
from .reader_substeps import PIN, initialized
from .reader_substeps_compare import read_report
from .reader_substeps_fields import read_frame
from .reader_route_exchange import aligned, forward, inputs, measure, programs
from .reader_substeps_keys import candidates
from .structured_smoke import clock


def restrictions(pairs, bank):
    """Build the operation filter independently, then intersect it with the key filter."""
    x, op, gold, loc, _ = bank
    calls, _ = donors(pairs)
    rows = x[:, 2:98].reshape(-1, 24, 4)
    asked = torch.tensor([operation_mask(q, "asked") for q in calls])
    require(torch.equal(asked, rows[:, :, 1] == op[:, None]), "Different operation or order")
    relations = dict(any=torch.ones_like(asked), asked=asked, other=~asked)
    keys, swapped_answer = candidates(bank)
    keys["free"] = torch.ones_like(asked)
    masks = {}
    for key in KEY:
        for mode in OP:
            mask = keys[key] & relations[mode]
            width = (12 if key == "free" else 1)*(2 if mode == "any" else 1)
            require(bool((mask.sum(1) == width).all())
                    and bool((mask[torch.arange(len(x)), loc[:, 1]] ==
                              (mode != "other" and key != "swapped")).all()), "Wrong intersection")
            masks[key, mode] = mask
    other = rows[masks["correct", "other"]][:, 3]
    require(bool((other != gold[:, 0]).all()), "Indistinguishable opposite operation")
    return masks, swapped_answer, other


def followed_other(output, opposite, original):
    response = output[original]
    return int(((response[:, 0] == opposite[original]) & (response[:, 1] == STOP)).sum())


@torch.inference_mode()
def diagnostic(net, panel, pairs, device, reference):
    net.eval()
    bank, strata, _, _, _ = panel
    repeat, shift = aligned(pairs, bank)
    masks, wrong, opposite = restrictions(pairs, bank)
    native, saved = forward(net, bank, device, capture=True)
    for name, (names, idx) in strata.items():
        counts, flags = score(bank[2][idx], native[0][idx], names)
        target = reference["cells"][name]
        last = target["stages"][-1]
        require(target["groups"] == flags and all(last[k] == v for k, v in counts.items() if k != "edits")
                and all(last["edits"][e][k] == v for e, values in counts["edits"].items()
                        for k, v in values.items()),
                "Capture changed native response")
    fixed = bank[0][:, 1] == bank[1]
    groupings = list(programs(bank, strata))
    scores, hits = {}, {}
    times = {}
    for first, weights in inputs(bank, saved, repeat, shift):
        if first not in FIRST:
            continue
        previous = None
        for a, b, c in CONDITIONS:
            if a != first:
                continue
            key = "_".join((a, b, c))
            begin = clock(device)
            obs, _ = forward(net, bank, device, weights, masks[b, c])
            if key == "self_free_any":
                require(all(torch.equal(s, t) for s, t in zip(native, obs, strict=True)), "Sham drift")
            if key == "repeat_free_any":
                require(all(torch.equal(s[fixed], t[fixed]) for s, t in zip(native, obs, strict=True)),
                        "Identity donor drift")
            require(torch.equal(weights[0].mean(1), obs[2]) if device == "cpu" else
                    torch.allclose(weights[0].mean(1), obs[2], atol=1e-6), "Wrong applied route")
            require(not obs[3][~masks[b, c]].any(), "Wrong second access")
            if previous is not None:
                require(torch.equal(previous, obs[2]), "First read changed under a second mask")
            previous = obs[2]
            scores[key], hits[key] = {}, {}
            for name, names, idx in groupings:
                scores[key][name], hits[key][name] = measure(bank, names, idx, obs, wrong)
                scores[key][name]["followed_other"] = followed_other(obs[0], opposite, idx[:, 0])
            times[key] = clock(device)-begin
    changes, patterns = summarize(hits, len(bank[0])//8)
    return dict(calls=len(bank[0]), cells=scores, changes=changes, patterns=patterns, seconds=times)


def run(parent, pin, length, source, job, expected, device):
    start = clock(device)
    require(job in schedule(), "Unknown operation diagnostic")
    step, seed, arm = job
    cfg, row = parent["design"], parent["rows"][-1]
    require((cfg["seed"], cfg["arch"], cfg["schedule"], cfg["parameters"], cfg["mini"],
             cfg["device"], cfg["torch"], row["step"], row["model"], cfg["parent"]) ==
            (seed, "packet", "staged", 30451712, False, device, str(torch.__version__), step, *expected),
            "Wrong endpoint")
    require(cfg["start"] == step-12288 and cfg["lag_parents"][-1] == expected[1]
            and cfg.get("presentation") == (None if arm == "original" else manifest(seed, arm, step)),
            "Wrong presentation or continuation")
    data = panels()
    require(digest(data) == PIN == cfg["panels"], "Panel mismatch")
    net, optimizer = initialized(seed, True, device, False)
    del optimizer
    require(identity(net) == cfg["initial"], "Different architecture or initialization")
    state = read_frame(source, pin, length, parent, False)
    require(source.read(1) == b"", "Trailing data")
    net.load_state_dict(state["net"])
    del state
    net.eval()
    require(identity(net) == row["model"], "Model mismatch")
    restored = clock(device)
    reports = {}
    for name in ("validation", "fresh"):
        before = clock(device)
        prepared = prepare({name: data[name]}, False)
        reference = row["scores"][name]["native"]
        require(evaluate(net, prepared, device, trace_dependency=True)[name] == reference,
                "Native scores changed")
        ready = clock(device)
        report = diagnostic(net, prepared[name], data[name], device, reference)
        reports[name] = dict(native=digest(reference), replay_s=ready-before,
                             operation_s=clock(device)-ready, **report)
    require(identity(net) == row["model"] and all(p.grad is None for p in net.parameters()),
            "Changed weights or gradients")
    return dict(plan=PLAN, seed=seed, arm=arm, step=step, checkpoint=pin, model=row["model"],
                parent=cfg["parent"], panels=PIN, restore_s=restored-start, elapsed=clock(device)-start,
                scores=reports)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("receipt", type=Path)
    cli.add_argument("index", type=int, choices=range(len(schedule())))
    cli.add_argument("exchanges", type=Path, help="Checked exchange aggregates")
    cli.add_argument("--source-fd", type=int, required=True)
    args = cli.parse_args()
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1 and args.source_fd >= 3, "Require dedicated stream")
    torch.cuda.set_per_process_memory_fraction(.0081)
    pin, size, _ = args.receipt.read_text().split()
    job = schedule()[args.index]
    ref = baseline(args.exchanges, job)
    parent = read_report(args.folder)
    require(pin == parent["sha256"] == ref["checkpoint"] and 365000000 < int(size) < 400000000,
            "Wrong receipt")
    with os.fdopen(args.source_fd, "rb") as stream:
        report = run(parent, pin, int(size), stream, job, (ref["model"], ref["parent"]), "cuda")
    verified(report, job, ref)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
