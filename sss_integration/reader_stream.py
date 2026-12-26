"""Read a fixed table online with sparse writes. Score only after the episode."""

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch

from sss.suites.ascii_school.reader_stream import episodes, inputs, panel
from sss.suites.ascii_school.structured_teaching import MASK, STOP
from .reader_cache import choose, generate, locate, prepare, renew
from .reader_cache_run import compare
from .reader_crossing import batch, count, decode, hits, run

PINS = ("b7d2a9cce4534e2077088d665dfa281834a06708b9fc02e975922e92a5649679",
        "a458e6497551f0ba9502e6a5de3baa0d99b3d6725dd0126a1ca9a1c6b07df27f")
SPARSE = ("pair", "single", "erase", "shift", "offset", "clean")
ARMS = (*SPARSE, "full")


def switch(net, banks, previous, x):
    """No reference to later requests, targets, support, grading or generated answers."""
    table = x[:, 2:98].reshape(8, 24, 4)
    start = perf_counter()
    scores = locate(net, x)
    pair = choose(scores, previous)
    times = Counter(selector=perf_counter()-start)
    new, predictions = {}, {}
    for name in SPARSE:
        start = perf_counter()
        where = pair
        if name == "offset":
            where = choose(scores, previous, True)
        if name == "shift":
            where = (pair+1) % 24
        kind = name if name in ("single", "erase") else "pair"
        new[name] = renew(net, banks[name], x[:, :2], table, where, kind)
        read = perf_counter()
        predictions[name] = generate(net, new[name], x[:, -1])
        times[name+"_write"] = read-start
        times[name+"_read"] = perf_counter()-read
    return new, scores, pair, predictions, times


@torch.inference_mode()
def online(net, episode):
    if episode.shape != (17, 8, 99) or not torch.equal(episode[:, :, 2:], episode[:1, :, 2:].expand(17, -1, -1)):
        raise ValueError("Expected a fixed table in each lane")
    times = Counter()
    begin = perf_counter()
    first, initial, logits = prepare(net, episode[0])
    previous = locate(net, episode[0])
    banks = dict.fromkeys(SPARSE, first)
    times["setup"] = perf_counter()-begin
    mark = perf_counter()
    replay = [compare(generate(net, first, episode[0, :, -1]), (initial, logits))]
    times["replay"] += perf_counter()-mark
    calls, choices, drift = [], [], []
    for x in episode[1:]:
        banks, previous, pair, result, extra = switch(net, banks, previous, x)
        times.update(extra)
        choices.append(pair)
        mark = perf_counter()
        full, symbol, raw = prepare(net, x)
        times["full"] += perf_counter()-mark
        mark = perf_counter()
        result["full"] = (symbol, raw)
        calls.append(result)
        replay.append(compare(generate(net, full, x[:, -1]), (symbol, raw)))
        times["replay"] += perf_counter()-mark
        mark = perf_counter()
        drift.append({k: count((v-full).abs().amax((1, 2, 4)) > .0001) for k, v in banks.items()})
        times["diagnosis"] += perf_counter()-mark
        # Only Clean resets to the dense reference. All other caches persist independently.
        banks["clean"] = full
    return initial, calls, torch.stack(choices), drift, replay, times


def change(a, b):
    return dict(retained=count(a & b), lost=count(a & ~b), gained=count(~a & b))


def pairs(a, b, correct):
    return dict(n=correct.numel(), both=count(correct), flips=count(~hits(a, b)))


def grade(initial, out, raw, truth, full):
    # Table, switch, row order, codebook, history, (symbol, stop).
    n = len(out)
    target = truth[:, 1:]
    correct = hits(out, target)
    blocks = correct.reshape(n, 4, -1).all(-1)
    retained = blocks[:, -2:].all(-1)
    old = torch.cat((initial.unsqueeze(1), out[:, :-1]), 1)
    changes = correct & hits(old, truth[:, :-1])
    edits = dict(adjacent=pairs(old, out, changes))
    for axis, name in ((2, "order"), (3, "payload"), (4, "history")):
        # The two interleaved requests are different. Only C and Q reconverge.
        sl = slice(None) if name != "history" else torch.arange(16) % 4 >= 2
        a, b = out[:, sl].unbind(axis)
        edits[name] = pairs(a, b, correct[:, sl].all(axis))
    at = torch.arange(3, 16, 4)
    for name, parity in (("key", 0), ("relation", 1)):
        use = (torch.arange(n)[:, None]+torch.arange(4)) % 2 == parity
        edits[name] = pairs(old[:, at][use], out[:, at][use], changes[:, at][use])
    labels = target[..., :1]
    margin = raw.gather(-1, labels)-raw.scatter(-1, labels, -torch.inf).amax(-1, keepdim=True)
    symbol_counts = out[..., 0].flatten().bincount()
    return dict(answers=count(correct), stops=count(out[..., 1] == STOP), margin=float(margin.double().mean()),
                distinct=count(symbol_counts > 0), most_common=int(symbol_counts.max()),
                by_step=[count(c) for c in correct.unbind(1)],
                disagreed=[count(~hits(a, b)) for a, b in zip(out.unbind(1), full.unbind(1), strict=True)],
                blocks=[count(c) for c in blocks.unbind(1)], episode=count(blocks.all(1)),
                transitions=[change(blocks[:, j-1], blocks[:, j]) for j in range(1, 4)], edits=edits), retained


def effects(flags):
    n = len(flags["pair"])
    rng = Random(7694)
    draws = [rng.choices(range(n), k=n) for _ in range(2000)]
    contrasts = {}
    for name in ARMS[1:]:
        a, b = flags["pair"], flags[name]
        delta = (a.int()-b.int()).tolist()
        samples = sorted(sum(delta[i] for i in ids) for ids in draws)
        contrasts[name] = dict(delta=sum(delta), low=samples[49], high=samples[1949], **change(b, a))
    return contrasts


def controls(net, x, truth):
    rows = x[:, :, :, 2:98].reshape(-1, 24, 4)
    match = (rows[:, :, :2] == x[:, :, :, :2].reshape(-1, 1, 2)).all(-1)
    if not (match.sum(-1) == 1).all():
        raise ValueError("Invalid scan")
    values = rows[match][:, 3]
    scan = torch.stack((values, torch.full_like(values, STOP)), 1).view_as(truth)
    if not torch.equal(scan, truth) or hits(truth[:, :-1], truth[:, 1:]).any():
        raise ValueError("Invalid target")
    target = truth[:, 1:]
    blind = decode(net, torch.full_like(x[0, 0], MASK))[0].reshape(1, 1, 2, 2, 2, 2)
    candidates = dict(scan=scan[:, 1:], shifted=target.roll(1, 0), blind=blind, previous=truth[:, :-1],
                      constant=target.flatten(0, -2)[0])
    return {k: count(hits(v.expand_as(target), target)[:, -8:].flatten(1).all(1)) for k, v in candidates.items()}


@torch.inference_mode()
def evaluate(net, examples):
    items = [e for ep in examples for step in ep for e in step]
    x, y, support, _ = batch(items, "cpu")
    n = len(examples)
    x = x.view(n, 17, 8, 99)
    truth = y.view(n, 17, 2, 2, 2, 2)
    support = support.view(n, 17, 8)
    start = perf_counter()
    jobs = []
    for j, ep in enumerate(x, 1):
        jobs.append(online(net, ep))
        if j % 8 == 0:
            print("tables", j, round(perf_counter()-start, 2), flush=True)
    elapsed = perf_counter()-start
    first, calls, choices, drift, replay, times = zip(*jobs, strict=True)
    initial = torch.stack(first).view(n, 2, 2, 2, 2)
    exact = torch.stack((support[:, 1:], support[:, :-1]), -1)
    located = torch.stack(choices) == exact
    locations = {k: [count(part) for part in values.unbind(1)]
                 for k, values in zip(("current", "previous", "both"),
                                      (located[..., 0], located[..., 1], located.all(-1)), strict=True)}
    diagnostics = {k: [sum(d[t][k] for d in drift) for t in range(16)] for k in SPARSE}
    agreement = {k: (max if k == "maximum" else sum)(row[k] for job in replay for row in job)
                 for k in ("changed", "outside", "maximum")}

    def collect(name, field):
        return torch.stack([item[name][field] for ep in calls for item in ep]).view(n, 16, 2, 2, 2, -1)

    full = collect("full", 0)
    scores, flags = {}, {}
    for name in ARMS:
        out = collect(name, 0)
        scores[name], flags[name] = grade(initial, out, collect(name, 1), truth, full)
        print(name, scores[name]["answers"], count(flags[name]), flush=True)
    return dict(controls=controls(net, x, truth), initial=count(hits(initial, truth[:, 0])),
                agreement=agreement, locations=locations, drift=diagnostics, timing=sum(times, Counter()),
                inference_s=elapsed, scores=scores, effects=effects(flags))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("stream", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("cell", choices=("packet_on", "packet_baseline", "packet_route"))
    p.add_argument("mode", choices=("single", "repeat", "new"))
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if torch.get_num_threads() != 2:
        raise ValueError("Expected two threads")

    def trial(net, _):
        start = perf_counter()
        groups = panel(a.stream.read_bytes())
        if inputs(groups) != PINS:
            raise ValueError("Wrong inputs")
        data = episodes(groups)
        ready = perf_counter()
        return dict(inputs=PINS, prepare_s=ready-start, **evaluate(net, data))

    result = run(a.root, a.seed, a.cell, a.mode, a.expected, trial)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000 or result["total_s"] > 3600:
        raise ValueError("Over budget")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, a.mode, result["total_s"], flush=True)


if __name__ == "__main__":
    main()
