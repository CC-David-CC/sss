"""Fit on practice, allocate a quarter of reruns, then score all counterfactuals."""

import argparse
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_budget import allocations, cases, panels, select
from sss.suites.ascii_school.structured_replication import fingerprint
from .reader_budget import FITS, addresses, decide, features, fit, locate, revisit
from .reader_retarget import batch, controls, hits, intervene, locations, measure, predicted, run

PINS = {
    "practice": ("cdcd4fdcce71cbbd1fc6ae9bc60c7216f6efde7699b51893ec0d68ab086198f4",
                 "88e711c48b7c78237ea0942b93faeeb55f6e08871f614e25d9031b9badb6f14d"),
    "validation": ("fbde9cba2fe9eb251d5abc532fdb5c01e3b8ca7bcbd5d5a0f06047e6ff1b9fbc",
                   "c95d633d2c8d8a54a18f4701b71865da4a2175f2c30ad4707670002c68ef0750"),
}


def joined(outputs):
    return tuple(torch.cat(t) for t in zip(*outputs, strict=True))


def write(net, x, ranks, mode):
    return joined(predicted(net, a, b, mode) for a, b in zip(x.split(8), ranks.split(8), strict=True))


def signed(one, two, y):
    return hits(two[0], y).int()-hits(one[0], y).int()


def combine(first, second, mask):
    return tuple(torch.where(mask[:, None], b, a) for a, b in zip(first, second, strict=True))


def counts(gain):
    return [int((gain == i).sum()) for i in (-1, 0, 1)]


def quality(scores, gain):
    return {k: dict(predicted=float(scores[k].mean()), observed=float(gain.double().mean()),
                    error=float((scores[k]-gain).square().mean())) for k in FITS}


@torch.inference_mode()
def practice(net, x, y):
    ranks = torch.cat([net(t)[-1][1][:, :, 2] for t in x.split(8)])
    one, two = [write(net, x, ranks, k) for k in ("single", "dual")]
    target = y[torch.arange(len(y)) ^ 2]
    gain = signed(one, two, target)
    inputs = features(x, one[1])
    weights = fit(inputs, gain)
    masks, scores = decide(inputs, weights)
    selected = combine(one, two, masks["joint"])
    return weights, dict(calibration=quality(scores, gain), gains=counts(gain),
                         first=int(hits(one[0], target).sum()), second=int(hits(two[0], target).sum()),
                         selected=int(hits(selected[0], target).sum()))


@torch.inference_mode()
def execute(net, x, weights):
    """No answers, supports, future returns or unchosen second reads are inputs."""
    start = perf_counter()
    scores, banks = joined(locate(net, piece) for piece in x.split(8))
    found = perf_counter()
    one = write(net, x, scores, "single")
    first = perf_counter()
    inputs = features(x, one[1])
    masks, predictions = decide(inputs, weights)
    rows = masks["joint"].nonzero().flatten()
    if len(rows)*4 != len(x) or len(rows) % 8:
        raise ValueError("Wrong allowance")
    pick = addresses(scores, "dual")
    allocated = perf_counter()
    extra = joined(revisit(net, x[i], x[i ^ 3], banks[i ^ 3], pick[i]) for i in rows.split(8))
    result = tuple(a.index_copy(0, rows, b) for a, b in zip(one, extra, strict=True))
    times = dict(location=found-start, first=first-found, decision=allocated-first,
                 extra=perf_counter()-allocated)
    return result, one, scores, masks, predictions, times


def effect(left, right):
    delta = left.int()-right.int()
    diffs = delta.reshape(-1, 32).sum(1).tolist()
    rng = Random(7688)
    draws = sorted(sum(rng.choices(diffs, k=len(diffs))) for _ in range(2000))
    return dict(delta=sum(diffs), low=draws[49], high=draws[1949], gained=int((delta > 0).sum()),
                lost=int((delta < 0).sum()), retained=int((left & right).sum()))


@torch.inference_mode()
def evaluate(net, x, y, support, weights):
    actual, one, ranks, masks, predictions, times = execute(net, x, weights)
    # Validation counterfactuals and answer-based scoring begin only after actual generation.
    mark = perf_counter()
    two = write(net, x, ranks, "dual")
    wrong = write(net, x, ranks, "offset")
    expected = combine(one, two, masks["joint"])
    if not torch.equal(actual[0], expected[0]):
        raise ValueError("Budgeted rerun disagrees with counterfactual")
    deviation = float((actual[1]-expected[1]).abs().max())
    raw = {k: joined(intervene(net, a, k) for a in x.split(8)) for k in ("free", "same")}
    shape = (len(x)//16, 2, 2, 2, 2)
    truth, free = y.view(*shape, 2), raw["free"][0].view(*shape, 2)
    if not torch.equal(raw["same"][0].view_as(free), free.flip(3)):
        raise ValueError("Recomputed donor changed free answer")
    checks = controls(net, x, truth)
    target = truth.flip(3).reshape(-1, 2)
    gain = signed(one, two, target)
    masks.update(best=torch.tensor(select(gain.tolist()), dtype=torch.bool),
                 worst=torch.tensor(select((-gain).tolist()), dtype=torch.bool), wrong=masks["joint"])
    raw.update(single=one, dual=two)
    for k, v in masks.items():
        raw[k] = actual if k == "joint" else combine(one, wrong if k == "wrong" else two, v)
    results, flags = {}, {}
    bit = features(x, one[1])[0].bool()
    for k, (out, logits) in raw.items():
        row, _ = measure(out.view_as(free), logits.view(*shape, -1), free, truth, "free" if k == "free" else "cross")
        flags[k] = hits(out, y if k == "free" else target)
        if k in masks:
            selected = masks[k]
            row.update(relation=int((selected & bit).sum()), by_gain=counts(gain[selected]),
                       prediction=float(predictions[k][selected].mean()) if k in FITS else None,
                       change=effect(flags[k], flags["single"]))
        results[k] = row
    ties = sum(1 for b in allocations(len(x)) if int((predictions["joint"][list(b)] ==
               predictions["joint"][list(b)].max()).sum()) > 1)
    return dict(controls=checks, times=times, scores=results, locations=locations(ranks, support),
                calibration=quality(predictions, gain), gains=counts(gain), ties=ties, max_deviation=deviation,
                reruns=int(masks["joint"].sum()), analysis_s=perf_counter()-mark,
                contrasts={k: effect(flags["joint"], v) for k, v in flags.items() if k not in ("joint", "free")})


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
        data = panels(a.stream.read_bytes())
        streams = {}
        for name, groups in data.items():
            examples = cases(groups, name)
            if (fingerprint(groups), digest([e.tokens() for e in examples])) != PINS[name]:
                raise ValueError("Unregistered questions")
            streams[name] = batch(examples, "cpu")
        ready = perf_counter()
        weights, fit_summary = practice(net, *streams["practice"][:2])
        trained = perf_counter()
        print("Practice complete", round(trained-start, 2), flush=True)
        result = evaluate(net, *streams["validation"][:3], weights)
        return dict(inputs=PINS, prepare_s=ready-start, fit_s=trained-ready, practice=fit_summary, **result)

    result = run(a.root, a.seed, a.cell, a.mode, a.expected, trial)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000 or result["total_s"] > 3600:
        raise ValueError("Over budget")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, a.mode, result["total_s"], flush=True)


if __name__ == "__main__":
    main()
