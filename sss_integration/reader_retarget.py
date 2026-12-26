"""Test externally commanded rewrites using only addresses predicted by the reader."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.suites.ascii_school.reader_retarget import ARMS, MODES, SELECTORS, cases, comparisons, panel
from sss.suites.ascii_school.structured_replication import fingerprint
from sss.suites.ascii_school.structured_teaching import MASK, STOP

from .reader_crossing import count, hits
from .reader_refresh import batch, bootstrap, decode, intervene, measure, refresh, replace_records, run


def addresses(scores, mode):
    if (mode not in MODES or scores.ndim != 2 or scores.size(1) != 24 or len(scores) % 4
            or not scores.isfinite().all()):
        raise ValueError("Invalid location scores")
    first = scores.argmax(1, keepdim=True)
    if mode == "single":
        return first
    if mode == "shift":
        return (first+1) % 24
    other = scores[torch.arange(len(scores)) ^ 3]
    second = other.scatter(1, first, -torch.inf).argmax(1, keepdim=True)
    if mode == "offset":
        second = (second+1) % 24
        second = (second+(second == first).long()) % 24
    return torch.cat((first, second), 1)


def predicted(net, x, scores, mode):
    pick = addresses(scores, mode)
    donor = torch.arange(len(x)) ^ 3
    rows = x[donor, 2:98].reshape(len(x), 24, 4)
    data = rows.gather(1, pick[..., None].expand(-1, -1, 4))
    return replace_records(net, x, pick, data, x[donor, :2] if mode == "stale" else x[:, :2])


def locations(scores, support):
    diagonal = torch.arange(len(scores)) ^ 3
    a, b = addresses(scores, "dual").unbind(1)
    previous = support[diagonal]
    ordered = (a == support) & (b == previous)
    unordered = ordered | ((b == support) & (a == previous))
    return dict(current=count(a == support), previous=count(b == previous),
                collisions=count(a == a[diagonal]), ordered=count(ordered), unordered=count(unordered),
                complete=count(ordered.view(-1, 16).all(1)))


def controls(net, tokens, truth):
    target = truth.flip(3)
    donor = tokens[torch.arange(len(tokens)) ^ 3, 2:98].reshape(-1, 24, 4)
    match = (donor[:, :, :2] == tokens[:, None, :2]).all(-1)
    if not (match.sum(1) == 1).all():
        raise ValueError("Nonunique lookup")
    payload = donor[match][:, -1]
    scan = torch.stack((payload, torch.full_like(payload, STOP)), 1).view_as(target)
    blind = decode(net, torch.full_like(tokens[:8], MASK))[0].repeat(len(tokens)//8, 1)
    if (not torch.equal(scan, target) or hits(target, truth).any()
            or hits(target, truth.flip((3, 4))).any() or not torch.equal(target, target.flip(2))):
        raise ValueError("Bad crossing")
    return {k: count(hits(v, target).flatten(1).all(1)) for k, v in dict(
        scan=scan, own=truth, diagonal=truth.flip((3, 4)), shifted=target.roll(1, 0),
        blind=blind.view_as(truth), constant=truth.flatten(0, -2)[0].expand_as(truth)).items()}


@torch.inference_mode()
def evaluate(net, groups):
    tokens, answer, support, _ = batch(cases(groups), "cpu")
    shape = (len(groups), 2, 2, 2, 2)
    truth = answer.view(*shape, 2)
    checks = controls(net, tokens, truth)
    parts = tokens.split(8)
    start = perf_counter()
    ranks = {k: [] for k in SELECTORS}
    for x in parts:
        stages = net(x)
        ranks["native"].append(stages[1][2].clone())
        ranks["helper"].append(stages[-1][1][:, :, 2].clone())
    selection_s = perf_counter()-start
    loc = {k: locations(torch.cat(s), support) for k, s in ranks.items()}
    scores, flags = {}, {}
    for arm in ARMS:
        start = perf_counter()
        if "_" in arm:
            name, mode = arm.split("_")
            output = [predicted(net, x, s, mode) for x, s in zip(parts, ranks[name], strict=True)]
        elif arm in ("recipient", "pair", "placebo"):
            output = [refresh(net, x, y, y, arm) for x, y in zip(parts, support.split(8), strict=True)]
        else:
            output = [intervene(net, x, arm) for x in parts]
        pred, logits = [torch.cat(t).view(*shape, -1) for t in zip(*output, strict=True)]
        if arm == "free":
            free = pred
        if arm == "same" and not torch.equal(pred, free.flip(3)):
            raise ValueError("Full recomputation changed answers")
        if arm == "cross":
            stale = pred
        if arm.endswith("_stale") and not torch.equal(stale, pred):
            raise ValueError("Stale header changed answers")
        scores[arm], flags[arm] = measure(pred, logits, free, truth, "free" if arm == "free" else "cross")
        scores[arm]["seconds"] = perf_counter()-start
        print(arm, scores[arm]["groups"], round(scores[arm]["seconds"], 2), flush=True)
    changes = {}
    for a, b in comparisons():
        delta = flags[a].int()-flags[b].int()
        changes[a+"-"+b] = dict(bootstrap(delta.tolist()), retained=count(flags[a] & flags[b]),
                                gained=count(delta > 0), lost=count(delta < 0))
    return dict(fresh=fingerprint(groups), controls=checks, selection_s=selection_s,
                locations=loc, scores=scores, changes=changes)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("cell", choices=("packet_on", "packet_baseline", "packet_route"))
    p.add_argument("mode")
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, a.seed, a.cell, a.mode, a.expected, lambda net, _: evaluate(net, panel()))
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000:
        raise ValueError("Oversize result")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.seed, a.cell, result["locations"], result["total_s"])


if __name__ == "__main__":
    main()
