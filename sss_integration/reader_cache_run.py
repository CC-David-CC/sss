"""Measure a request switch on a fixed table using frozen packet readers."""

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_cache import cases, panel
from sss.suites.ascii_school.structured_replication import fingerprint
from .reader_cache import answer, choose, generate, locate, prepare, renew
from .reader_crossing import count, decode, hits
from .reader_retarget import batch, controls, measure, run

PINS = ("71e7b6951b4ef829d5a93d31c0f6068f75ddd8b766eac815d10ef067a947af52",
        "2be0ccbd5a0819be4a713183e793ece4a520d64c6ccc274f5c15b7559a4f8324")
ARMS = ("pair", "stale", "full", "free", "single", "erase", "offset", "sham", "shift",
        "values", "keys", "fresh_keys", "scan_pair")


def effects(flags):
    x = flags["pair"]
    n = len(x)
    rng = Random(7693)
    draws = [rng.choices(range(n), k=n) for _ in range(2000)]
    result = {}
    for name in ARMS[1:]:
        y = flags[name]
        delta = (x.int()-y.int()).tolist()
        samples = sorted(sum(delta[i] for i in ids) for ids in draws)
        result[name] = dict(delta=sum(delta), low=samples[49], high=samples[1949], retained=count(x & y),
                            gained=count(x & ~y), lost=count(y & ~x))
    return result


def compare(test, reference):
    (tokens, logits), (expected, original) = test, reference
    close = torch.isclose(logits, original, atol=.0001, rtol=.00001)
    return dict(changed=count(~hits(tokens, expected)), outside=count(~close.all(-1)),
                maximum=float((logits-original).abs().max()))


def switch(net, x):
    times = Counter()
    ix = torch.arange(8)
    donor = ix ^ 3
    previous_x = x[donor]
    table = previous_x[:, 2:98].reshape(8, 24, 4)
    header, ask = x[:, :2], x[:, -1]
    start = perf_counter()
    old, tokens, logits = prepare(net, previous_x)
    previous = locate(net, previous_x)
    times["setup"] = perf_counter()-start
    pair, scores, pick, timing = answer(net, old, previous, header, table, ask)
    times.update(timing)
    times["pair"] = sum(timing.values())
    outputs = dict(pair=pair)

    # Only the references and diagnostics below index across independent calls.
    start = perf_counter()
    outputs["stale"] = generate(net, old, ask)
    times["stale"] = perf_counter()-start
    start = perf_counter()
    full = old[ix ^ 1]
    outputs["full"] = generate(net, full, ask)
    times["full"] = perf_counter()-start
    start = perf_counter()
    outputs["free"] = decode(net, x)
    times["free"] = perf_counter()-start

    def scan(query):
        match = (table[:, :, :2] == query[:, None]).all(-1)
        if not (match.sum(1) == 1).all():
            raise ValueError("Nonunique record")
        return match.long().argmax(1)

    exact = torch.stack((scan(header), scan(previous_x[:, :2])), 1)
    for arm in ARMS[4:]:
        start = perf_counter()
        where = pick
        if arm == "offset":
            where = choose(scores, previous, True)
        elif arm == "shift":
            where = (pick+1) % 24
        elif arm == "scan_pair":
            where = exact
        query = previous_x[:, :2] if arm == "sham" else header
        kind = arm if arm in ("single", "erase", "values", "keys") else "pair"
        bank = renew(net, old, query, table, where, kind)
        if arm == "fresh_keys":
            bank[:, :, 0] = full[:, :, 0]
        outputs[arm] = generate(net, bank, ask)
        times[arm] = perf_counter()-start

    replay = dict(stale=compare(outputs["stale"], (tokens, logits)),
                  full=compare(outputs["full"], (tokens[ix ^ 1], logits[ix ^ 1])),
                  free=compare(outputs["free"], (tokens[donor], logits[donor])),
                  sham=compare(outputs["sham"], outputs["stale"]))
    collision = pick[:, 0] == previous.argmax(1)
    return outputs, times, replay, pick, exact, collision, old[0].nbytes


@torch.inference_mode()
def evaluate(net, x, y, support):
    shape = (len(x)//16, 2, 2, 2, 2)
    start = perf_counter()
    jobs = [switch(net, part) for part in x.split(8)]
    inference = perf_counter()-start
    outputs, times, replay, picks, exact, collisions, sizes = zip(*jobs, strict=True)
    pick, expected = torch.cat(picks), torch.cat(exact)
    if (not torch.equal(expected[:, 0], support)
            or not torch.equal(expected[:, 1], support[torch.arange(len(x)) ^ 3])
            or len(set(sizes)) != 1):
        raise ValueError("Scan or cache mismatch")
    right = pick == expected
    loc = dict(current=count(right[:, 0]), previous=count(right[:, 1]), ordered=count(right.all(1)),
               complete=count(right.view(-1, 32).all(1)), collisions=count(torch.cat(collisions)))
    agreement = {}
    for arm in replay[0]:
        agreement[arm] = {k: (max if k == "maximum" else sum)(r[arm][k] for r in replay)
                          for k in replay[0][arm]}
    timing = sum(times, Counter())
    truth = y.view(*shape, 2)
    checks = controls(net, x, truth)
    free = torch.cat([o["free"][0] for o in outputs]).view_as(truth)
    flags, scores = {}, {}
    for arm in ARMS:
        out, raw = (torch.cat([o[arm][i] for o in outputs]).view(*shape, -1) for i in range(2))
        row, flags[arm] = measure(out, raw, free, truth, "free" if arm == "free" else "cross")
        correct = hits(out, truth if arm == "free" else truth.flip(3))
        counts = out[..., 0].flatten().bincount()
        row.update(by_request=[count(v) for v in correct.unbind(1)], distinct=count(counts > 0),
                   most_common=int(counts.max()), seconds=timing[arm])
        scores[arm] = row
        print(arm, row["groups"], row["answers"], round(row["seconds"], 2), flush=True)
    return dict(controls=checks, locations=loc, agreement=agreement, cache_bytes=sizes[0],
                timing=timing, inference_s=inference, scores=scores, effects=effects(flags))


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
        items = cases(groups)
        if (fingerprint(groups), digest([e.tokens() for e in items])) != PINS:
            raise ValueError("Wrong inputs")
        data = batch(items, "cpu")
        ready = perf_counter()
        return dict(inputs=PINS, prepare_s=ready-start, **evaluate(net, *data[:3]))

    result = run(a.root, a.seed, a.cell, a.mode, a.expected, trial)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000 or result["total_s"] > 3600:
        raise ValueError("Over budget")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, a.mode, result["total_s"], flush=True)


if __name__ == "__main__":
    main()
