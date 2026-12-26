"""Measure cross-view consistency when only one of four calls receives a rerun."""

import argparse
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_budget import cases as practice_cases, select
from sss.suites.ascii_school.reader_coordination import cases, panels, policies, pooled
from sss.suites.ascii_school.structured_replication import fingerprint

from .reader_budget import addresses, design, features, locate, revisit
from .reader_budget_run import PINS, combine, joined, practice, signed, write
from .reader_retarget import batch, controls, hits, intervene, locations, measure, run

FRESH = ("5a6d56c58df50d24e3de5bb920680bff72e40caabea6d1e067863cce21ed395c",
         "b88196aab6a0219d9e37074c75cb7202849ed33bc7b53c85fcfb9485d12136e4")


def allocate(x, logits, weights):
    inputs = features(x, logits)
    scores = {key: (design(key, *inputs)@weights[key]).tolist() for key in ("joint", "request")}
    masks = policies(scores["joint"], scores["request"])
    return {k: torch.tensor(mask, dtype=torch.bool) for k, mask in masks.items()}


def summary(mask):
    slots = mask.view(-1, 4, 8).int()
    if not (slots.sum(1) == 1).all():
        raise ValueError("Bad allocation")
    winners = slots.argmax(1)
    distinct = slots.any(2).sum(1)
    return dict(switched=int((winners[:, :4] != winners[:, 4:]).sum()),
                relation=int((winners % 2).sum()), slots=[int((distinct == n).sum()) for n in range(1, 5)])


def effect(left, right, width):
    delta = left.int()-right.int()
    pair = delta.view(-1, width).sum(1).tolist()
    rng = Random(7692)
    draws = sorted(sum(rng.choices(pair, k=len(pair))) for _ in range(2000))
    return dict(delta=sum(pair), low=draws[49], high=draws[1949], retained=int((left & right).sum()),
                gained=int((delta > 0).sum()), lost=int((delta < 0).sum()))


@torch.inference_mode()
def execute(net, x, weights):
    start = perf_counter()
    ranks, banks = joined(locate(net, piece) for piece in x.split(8))
    found = perf_counter()
    first = write(net, x, ranks, "single")
    ready = perf_counter()
    masks = allocate(x, first[1], weights)
    indices = masks["bundle"].nonzero().flatten()
    if len(indices)*4 != len(x) or len(indices) % 8:
        raise ValueError("Wrong budget")
    pick = addresses(ranks, "dual")
    allocated = perf_counter()
    extra = joined(revisit(net, x[i], x[i ^ 3], banks[i ^ 3], pick[i]) for i in indices.split(8))
    actual = tuple(a.index_copy(0, indices, b) for a, b in zip(first, extra, strict=True))
    times = dict(location=found-start, first=ready-found, decision=allocated-ready,
                 extra=perf_counter()-allocated)
    return actual, first, ranks, masks, times


@torch.inference_mode()
def evaluate(net, x, y, support, weights):
    actual, one, ranks, masks, times = execute(net, x, weights)
    mark = perf_counter()
    two = write(net, x, ranks, "dual")
    wrong = write(net, x, ranks, "offset")
    expected = combine(one, two, masks["bundle"])
    if not torch.equal(actual[0], expected[0]):
        raise ValueError("Counterfactual changed generated symbols")
    deviation = float((actual[1]-expected[1]).abs().max())
    raw = {k: joined(intervene(net, a, k) for a in x.split(8)) for k in ("free", "same")}
    shape = (len(x)//16, 2, 2, 2, 2)
    truth = y.view(*shape, 2)
    free = raw["free"][0].view_as(truth)
    if not torch.equal(raw["same"][0].view_as(truth), free.flip(3)):
        raise ValueError("Full recomputation drift")
    checks = controls(net, x, truth)
    target = truth.flip(3).reshape(-1, 2)
    gain = signed(one, two, target).tolist()
    masks.update(best=torch.tensor(select(gain), dtype=torch.bool),
                 best_bundle=torch.tensor(select(pooled(gain, 8)), dtype=torch.bool))
    raw.update(single=one, dual=two)
    for name, mask in masks.items():
        raw[name] = actual if name == "bundle" else combine(one, wrong if name == "wrong" else two, mask)
    scores, answers, families = {}, {}, {}
    for name, (out, logits) in raw.items():
        scores[name], families[name] = measure(out.view_as(free), logits.view(*shape, -1), free, truth,
                                               "free" if name == "free" else "cross")
        answers[name] = hits(out, y if name == "free" else target)
        if name in masks:
            scores[name].update(summary(masks[name]))
    effects = {name: dict(answers=effect(answers["bundle"], answers[name], 32),
                          groups=effect(families["bundle"], families[name], 2))
               for name in raw if name != "bundle"}
    return dict(controls=checks, times=times, scores=scores, locations=locations(ranks, support),
                reruns=int(masks["bundle"].sum()), effects=effects, max_deviation=deviation,
                analysis_s=perf_counter()-mark)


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
        pins = dict(practice=PINS["practice"], validation=FRESH)
        for name, groups in data.items():
            examples = cases(groups) if name == "validation" else practice_cases(groups, name)
            if (fingerprint(groups), digest([e.tokens() for e in examples])) != pins[name]:
                raise ValueError("Wrong split")
            streams[name] = batch(examples, "cpu")
        ready = perf_counter()
        weights, training = practice(net, *streams["practice"][:2])
        trained = perf_counter()
        print("Practice complete", round(trained-start, 2), flush=True)
        result = evaluate(net, *streams["validation"][:3], weights)
        return dict(inputs=pins, prepare_s=ready-start, fit_s=trained-ready, practice=training, **result)

    result = run(a.root, a.seed, a.cell, a.mode, a.expected, trial)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000 or result["total_s"] > 3600:
        raise ValueError("Over budget")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, a.mode, result["total_s"], flush=True)


if __name__ == "__main__":
    main()
