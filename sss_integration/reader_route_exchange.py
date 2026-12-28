"""Frozen packet reads with separate first-route and second-key interventions."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_route_exchange import (
    CONDITIONS, NAMES, PLAN, contrasts, donors, schedule,
)
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_substeps_row_recovery import manifest
from sss.suites.ascii_school.structured_teaching import STOP
from .dnpa_probe import identity
from .reader_ba_long import require
from .reader_compose_eval import evaluate, prepare, score
from .reader_substeps import PIN, initialized
from .reader_substeps_compare import read_report
from .reader_substeps_fields import read_frame
from .reader_substeps_keys import candidates, generate, paired
from .structured_smoke import clock


def aligned(pairs, bank):
    """Bind every donor to the forward census before looking up a weight."""
    calls, rows = donors(pairs)
    x, op, y, loc, _ = bank
    left, right = zip(*(q.inputs() for q in calls))
    require(torch.equal(x, torch.tensor(left)) and torch.equal(op, torch.tensor(right)),
            "Changed request order")
    repeat, shift = torch.tensor(rows).T
    by_op = torch.arange(len(x)).reshape(-1, 4, 12)
    changed = by_op.roll(-1, -1).reshape(-1)
    require(torch.equal(x[repeat], x) and torch.equal(op[repeat], x[:, 1])
            and torch.equal(x[shift], x[changed]) and torch.equal(op[shift], x[:, 1])
            and torch.equal(loc[repeat, 0], loc[:, 0]) and torch.equal(loc[shift, 0], loc[changed, 0])
            and bool((loc[shift, 0] != loc[:, 0]).all()) and bool((y[changed, 0] != y[:, 0]).all()),
            "Bad first donor")
    return repeat, shift


@contextmanager
def exchange(net, weights, capture):
    """Only the answer prompt reads recipient values through another set of weights."""
    layer = net.layers[3]
    require(net.packet and not torch.is_grad_enabled() and not any(m.training for m in net.modules())
            and "packets" not in vars(layer), "Expected unmodified frozen packet reader")
    original = layer.packets
    seen = []

    def read(q, k, v, n):
        base, own, values = original(q, k, v, n)
        j = len(seen)
        require(j < 2 and q.size(2) == 99+j and n == 24, "Changed generation order")
        seen.append(j)
        if capture is not None:
            capture.append(own.cpu())
        if weights is None:
            return base, own, values
        donor = weights[j]
        require(donor.shape == own.shape and donor.dtype == own.dtype and donor.device == own.device,
                "Unmatched attention heads")
        # Match Bank.read's matrix shape also on the stop pass. Keep the
        # original stop query's output and discard the duplicate product.
        prompt = (donor.unsqueeze(2).expand(-1, -1, 1+j, -1) @ values)[:, :, :1]
        return torch.cat((base[:, :, :98], prompt, base[:, :, 99:]), 2), donor, values

    layer.packets = read
    try:
        yield
        require(seen == [0, 1], "Incomplete exchange")
    finally:
        del layer.packets


def forward(net, bank, device, weights=None, mask=None, *, capture=False):
    x, op = bank[:2]
    chunks, saved = [], []
    for start in range(0, len(x), 32):
        s = slice(start, start+32)
        batch = None if weights is None else weights[:, s].to(device)
        allowed = None if mask is None else mask[s].to(device)
        records = [] if capture else None
        with exchange(net, batch, records):
            result = generate(net, x[s].to(device), op[s].to(device), allowed)
        chunks.append(tuple(t.cpu() for t in result))
        if capture:
            saved.append(torch.stack(records))
    return tuple(torch.cat(t) for t in zip(*chunks, strict=True)), torch.cat(saved, 1) if capture else None


def inputs(bank, captured, repeat, shift):
    n = len(bank[0])
    require(captured.shape[:2] == (2, n) and captured.shape[-1] == 24
            and bool((captured >= 0).all()) and torch.allclose(captured.sum(-1), torch.ones_like(captured[..., 0])),
            "Invalid first attention")
    expected = bank[3][:, 0]
    for mode, idx in (("self", None), ("repeat", repeat), ("shift", shift),
                      ("row", None), ("wrong", shift)):
        if mode in ("row", "wrong"):
            where = expected if idx is None else expected[idx]
            weights = torch.nn.functional.one_hot(where, 24).to(captured.dtype)[None, :, None].expand_as(captured)
        else:
            weights = captured if idx is None else captured[:, idx]
        yield mode, weights


def programs(bank, strata):
    x, op = bank[:2]
    for family, (names, idx) in strata.items():
        first = x[idx[:, 0], 1]-12
        second = op[idx[:, 0]]-12
        for i, name in enumerate(NAMES):
            if (name == "BA") == (family == "omitted"):
                subset = idx[2*first+second == i]
                require(len(subset) == len(x)//8, "Missing program")
                yield name, names, subset


def measure(bank, names, idx, result, wrong):
    _, _, y, loc, _ = bank
    answers, logits, first, second = result
    row, flags = score(y[idx], answers[idx], names)
    orig = idx[:, 0]
    stopped = answers[orig, 1] == STOP
    hits = (answers[orig] == y[orig]).all(-1)
    a = first[orig].argmax(-1) == loc[orig, 0]
    b = second[orig].argmax(-1) == loc[orig, 1]
    raw = logits[orig]
    gold = y[orig, :1]
    margin = raw.gather(1, gold)-raw.scatter(1, gold, -torch.inf).amax(1, keepdim=True)
    followed = stopped & (answers[orig, 0] == wrong[orig])
    row.update(first=int(a.sum()), second=int(b.sum()), joint=int((a & b).sum()),
               exact_joint=int((a & b & hits).sum()), followed_swap=int(followed.sum()),
               margin=float(margin.mean()))
    return row, dict(exact=hits, strict=torch.tensor(flags, dtype=torch.bool))


@torch.inference_mode()
def diagnostic(net, panel, pairs, device, reference):
    net.eval()
    bank, strata, _, _, _ = panel
    repeat, shift = aligned(pairs, bank)
    masks, wrong = candidates(bank)
    masks["free"] = torch.ones_like(masks["correct"])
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
        for a, b in CONDITIONS:
            if a != first:
                continue
            key = a+"_"+b
            begin = clock(device)
            obs, _ = forward(net, bank, device, weights, masks[b])
            if key == "self_free":
                require(all(torch.equal(s, t) for s, t in zip(native, obs, strict=True)), "Sham drift")
            if key == "repeat_free":
                require(all(torch.equal(s[fixed], t[fixed]) for s, t in zip(native, obs, strict=True)),
                        "Identity donor drift")
            require(torch.equal(weights[0].mean(1), obs[2]) if device == "cpu" else
                    torch.allclose(weights[0].mean(1), obs[2], atol=1e-6), "Wrong applied route")
            require(not obs[3][~masks[b]].any(), "Wrong second access")
            scores[key], hits[key] = {}, {}
            for name, names, idx in groupings:
                scores[key][name], hits[key][name] = measure(bank, names, idx, obs, wrong)
            times[key] = clock(device)-begin
    changes = {}
    for source, dest in contrasts():
        left, right = "_".join(source), "_".join(dest)
        changes[left+"_to_"+right] = {
            p: {k: paired(hits[left][p][k], hits[right][p][k]) for k in ("exact", "strict")}
            for p in NAMES}
    return dict(calls=len(bank[0]), cells=scores, changes=changes, seconds=times)


def run(parent, pin, length, source, job, expected, device):
    start = clock(device)
    require(job in schedule(), "Unknown exchange")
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
                             exchange_s=clock(device)-ready, **report)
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
    cli.add_argument("checkpoint")
    cli.add_argument("model")
    cli.add_argument("parent")
    cli.add_argument("--source-fd", type=int, required=True)
    args = cli.parse_args()
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1 and args.source_fd >= 3, "Require dedicated stream")
    torch.cuda.set_per_process_memory_fraction(.0081)
    pin, size, _ = args.receipt.read_text().split()
    require(pin == args.checkpoint and 365000000 < int(size) < 400000000, "Wrong receipt")
    with os.fdopen(args.source_fd, "rb") as stream:
        report = run(read_report(args.folder), pin, int(size), stream, schedule()[args.index],
                     (args.model, args.parent), "cuda")
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
