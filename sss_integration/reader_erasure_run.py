"""Paired erasure and rewrite tests without exporting individual outcomes."""

import argparse
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_erasure import cases, panel
from sss.suites.ascii_school.structured_replication import fingerprint
from .reader_budget import locate
from .reader_crossing import count, hits, intervene as base
from .reader_erasure import ACTIONS, intervene
from .reader_retarget import batch, controls, locations, measure, run

PINS = ("c5c1fa0f00da95d8fa71b4a0a509af18049ac0683e493f98115cce8d0bbc2180",
        "97eb559fcaebb48c9318abeb428a1feff591d43b1fbfe59860c6b7fce073a6f1")
ARMS = ("free", "same", "cross", *ACTIONS)


def comparisons():
    for arm in ARMS:
        if arm != "single":
            yield arm, "single"
    for a, others in (("dual", ("zero", "mean", "dual_offset")), ("zero", ("zero_offset", "current")),
                      ("mean", ("mean_offset",)), ("early", ("late",))):
        for b in others:
            yield a, b


def effects(flags):
    n = len(flags["single"])
    rng = Random(7689)
    draws = [rng.choices(range(n), k=n) for _ in range(2000)]
    result = {}
    for a, b in comparisons():
        x, y = flags[a], flags[b]
        delta = (x.int()-y.int()).tolist()
        samples = sorted(sum(delta[i] for i in ids) for ids in draws)
        result[a+"-"+b] = dict(delta=sum(delta), low=samples[49], high=samples[1949], retained=count(x & y),
                                gained=count(x & ~y), lost=count(y & ~x))
    return result


@torch.inference_mode()
def evaluate(net, x, y, support):
    start = perf_counter()
    shape = (len(x)//16, 2, 2, 2, 2)
    truth = y.view(*shape, 2)
    checks = controls(net, x, truth)
    packs = [(part, *locate(net, part)) for part in x.split(8)]
    addresses = locations(torch.cat([s for _, s, _ in packs]), support)
    setup = perf_counter()-start
    flags, scores = {}, {}
    for arm in ARMS:
        mark = perf_counter()
        outputs = [intervene(net, part, s, values, arm) if arm in ACTIONS else base(net, part, arm)
                   for part, s, values in packs]
        out, raw = (torch.cat(parts).view(*shape, -1) for parts in zip(*outputs, strict=True))
        if arm == "free":
            free = out
        if arm == "same" and not torch.equal(out, free.flip(3)):
            raise ValueError("Free response drift")
        if arm == "single":
            single = out
        if arm.startswith("sham") and not torch.equal(out, single):
            raise ValueError("Stale response drift")
        row, flags[arm] = measure(out, raw, free, truth, "free" if arm == "free" else "cross")
        right = hits(out, truth if arm == "free" else truth.flip(3))
        counts = out[..., 0].flatten().bincount()
        row.update(by_request=[count(v) for v in right.unbind(1)], distinct=count(counts > 0),
                   most_common=int(counts.max()), seconds=perf_counter()-mark)
        scores[arm] = row
        print(arm, row["groups"], row["answers"], round(row["seconds"], 2), flush=True)
    return dict(controls=checks, selection_s=setup, locations=addresses, scores=scores, effects=effects(flags))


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
    if len(payload)+1 > 4_000_000 or result["total_s"] > 2700:
        raise ValueError("Over budget")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, a.mode, result["total_s"], flush=True)


if __name__ == "__main__":
    main()
