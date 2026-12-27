"""Diagnostic key access at the second read of a frozen packet composer."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .dnpa_probe import identity
from .reader_ba_long import require, restore
from .reader_compose_eval import evaluate, prepare, score
from .reader_substeps import PIN, initialized
from .reader_substeps_compare import read_report
from .reader_substeps_fields import read_frame
from .structured_smoke import clock


def candidates(bank):
    x, op, y, loc, _ = bank
    rows = x[:, 2:98].reshape(-1, 24, 4)
    which = torch.arange(len(x))
    key = rows[which, loc[:, 0], 3]-PAYLOAD
    require(torch.equal(rows[which, loc[:, 1], 0], key), "Wrong intermediate")
    masks = {}
    for name, ids in (("correct", key), ("swapped", key ^ 1)):
        m = rows[:, :, 0] == ids[:, None]
        require(bool((m.sum(1) == 2).all()), "Need both operations")
        selected = m & (rows[:, :, 1] == op[:, None])
        require(bool((selected.sum(1) == 1).all()), "Ambiguous relation")
        end = rows[selected][:, 3]
        require(bool(((end == y[:, 0]) == (name == "correct")).all()), "Wrong swap")
        masks[name] = m
    return masks, end


@contextmanager
def restrict(net, allowed):
    """Recompute only block six's prompt read. Leave header, records and stop untouched."""
    layer = net.layers[5]
    require(net.packet and not torch.is_grad_enabled() and not any(m.training for m in net.modules())
            and "packets" not in vars(layer), "Frozen packet diagnostic only")
    original = layer.packets

    def read(q, k, v, n):
        base, _, values = original(q, k, v, n)
        require(n == 24 and allowed.shape == (len(q), n) and allowed.dtype == torch.bool,
                "Bad source mask")
        # Match Bank.read including both queries on the second generation pass.
        query = q[:, :, 98:]
        keys = k[:, :, 3:98:4]
        scores = (query @ keys.transpose(-2, -1))*query.size(-1)**-.5
        weight = scores.masked_fill(~allowed[:, None, None], -torch.inf).softmax(-1)
        prompt = (weight @ values)[:, :, :1]
        return torch.cat((base[:, :, :98], prompt, base[:, :, 99:]), dim=2), weight[:, :, 0], values

    layer.packets = read
    try:
        yield
    finally:
        del layer.packets


def generate(net, x, op, mask):
    def free():
        stages = net(x, op)
        logits = stages[-1][0][:, 0]
        symbol = logits.argmax(-1)
        stop = net(x, op, symbol)[-1][0][:, 1].argmax(-1)
        return torch.stack((symbol, stop), 1), logits, stages[1][2], stages[2][2]

    if mask is None:
        return free()
    with restrict(net, mask):
        return free()


def paired(before, after):
    return dict(kept=int((before & after).sum()), lost=int((before & ~after).sum()),
                gained=int((~before & after).sum()))

@torch.inference_mode()
def diagnostic(net, panel, device, expected):
    net.eval()
    bank, strata, _, _, tables = panel
    x, op, y, loc, _ = bank
    masks, wrong = candidates(bank)
    arms = {"native": None, "sham": torch.ones_like(masks["correct"]), **masks}
    data = {}
    for mode, mask in arms.items():
        chunks = []
        for start in range(0, len(y), 32):
            s = slice(start, start+32)
            z = generate(net, x[s].to(device), op[s].to(device), None if mask is None else mask[s].to(device))
            chunks.append(tuple(v.cpu() for v in z))
        obs = tuple(torch.cat(v) for v in zip(*chunks, strict=True))
        if mode == "sham":
            require(all(torch.equal(a, b) for a, b in zip(data["native"], obs, strict=True)), "Sham drift")
        if mode in masks:
            require(torch.equal(data["native"][2], obs[2]) and not obs[3][~mask].any(), "Wrong restriction")
        data[mode] = obs
    out = {}
    for name, (names, idx) in strata.items():
        original = idx[:, 0]
        hits, groups, summary = {}, {}, {}
        for mode, (answers, logits, first, second) in data.items():
            result, flags = score(y[idx], answers[idx], names)
            hit = hits[mode] = (answers[original] == y[original]).all(-1)
            groups[mode] = torch.tensor(flags).bool()
            if mode == "native":
                ref = expected["cells"][name]
                require(flags == ref["groups"] and all(result[k] == ref["stages"][-1][k]
                        for k in ("common", "exact", "stop", "strict")), "Native output drift")
            pred = second[original].argmax(-1)
            rows = x[original, 2:98].reshape(-1, 24, 4)
            i = torch.arange(len(rows))
            source = rows[i, pred, 0]
            key = rows[i, loc[original, 1], 0]
            where = pred == loc[original, 1]
            gold = y[original, :1]
            raw = logits[original]
            margin = raw.gather(1, gold)-raw.scatter(1, gold, -torch.inf).amax(1, keepdim=True)
            follows = (answers[original, 0] == wrong[original]) & (answers[original, 1] == STOP)
            result.update(n=len(original), source=int((source == key).sum()), second=int(where.sum()),
                          first=int((first[original].argmax(-1) == loc[original, 0]).sum()),
                          exact_there=int((where & hit).sum()), followed_swap=int(follows.sum()),
                          margin=float(margin.mean()))
            if mode == "correct":
                require(result["source"] == len(original), "Missed correct access")
            if mode == "swapped":
                require(not result["source"] and bool((source == (key ^ 1)).all()), "Missed swap")
            summary[mode] = result
        pairs = {}
        for a, b in (("native", "correct"), ("native", "swapped"), ("swapped", "correct")):
            pairs[a+"_to_"+b] = dict(exact=paired(hits[a], hits[b]), strict=paired(groups[a], groups[b]))
        out[name] = dict(arms=summary, changes=pairs)
    return dict(tables=tables, cells=out)


def run(parent, pin, size, seed, source, device):
    start = clock(device)
    row = parent["rows"][-1]
    cfg = parent["design"]
    require((cfg["arch"], cfg["schedule"], cfg["seed"], cfg["device"], cfg["torch"], cfg["mini"],
             cfg["parameters"], row["step"]) == ("packet", "staged", seed, device, str(torch.__version__),
                                                 False, 30451712, 49152), "Wrong checkpoint")
    data = panels()
    require(digest(data) == PIN == cfg["panels"], "Changed panels")
    panel = prepare({"fresh": data["fresh"]}, False)
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == cfg["initial"], "Wrong initialization")
    state = read_frame(source, pin, size, parent, False)
    require(not source.read(1), "Unexpected checkpoint data")
    restore(net, opt, state, device)
    del opt, state
    reference = row["scores"]["fresh"]["native"]
    require(evaluate(net, panel, device, trace_dependency=True)["fresh"] == reference, "Free replay drift")
    ready = clock(device)
    results = diagnostic(net, panel["fresh"], device, reference)
    require(identity(net) == row["model"] and all(p.grad is None for p in net.parameters()), "Model drift")
    return dict(seed=seed, step=49152, checkpoint=pin, model=row["model"], replay=digest(reference),
                replay_s=ready-start, diagnostic_s=clock(device)-ready, **results)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("parent", type=Path)
    p.add_argument("receipt", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("pin")
    p.add_argument("--source-fd", type=int, required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1 and args.source_fd >= 3, "Need single device and dedicated stream")
    torch.cuda.set_per_process_memory_fraction(.0081)
    seal, length, _ = args.receipt.read_text().split()
    require(seal == args.pin and 0 < int(length) <= 400000000, "Different source")
    with os.fdopen(args.source_fd, "rb") as incoming:
        report = run(read_report(args.parent), seal, int(length), args.seed, incoming, "cuda")
    print(json.dumps(report, allow_nan=False))
