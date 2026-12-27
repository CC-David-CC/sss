"""Unassisted, free symbol and stop tests for one read and reader reuse."""

import torch

from sss.suites.ascii_school.structured_teaching import ASK, MASK, PAYLOAD, STOP
from .reader_compose_eval import evaluate, infer, prepare, score, stages


def prepare_tests(panels):
    return prepare(panels, True), prepare(panels, False)


def records(bank, prompt):
    x, op, y, loc, _ = bank
    if op is not None or prompt not in (ASK, 29, 30):
        raise ValueError("Unknown single-call prompt")
    rows = x[:, 2:98].reshape(len(x), 24, 4)
    evidence = rows[torch.arange(len(x)), loc[:, 0]]
    if not torch.equal(evidence[:, 3], y[:, 0]) or not (x[:, -1] == ASK).all():
        raise ValueError("Wrong single-call panel")
    x, y = x.clone(), y.clone()
    x[:, -1] = prompt
    if prompt == 29:
        y[:, 0] = evidence[:, 2]
    elif prompt == 30:
        y[:, 0] -= PAYLOAD
    return x, y


def identify(result, x, y, names, idx, j):
    ids = idx[:, 0]
    row = result["route"][ids, j].argmax(-1)
    facts = x[ids, 2:98].reshape(len(ids), 24, 4)
    match = facts[torch.arange(len(ids)), row, :2] == x[ids, :2]
    right = match.all(1)
    generated = result["outputs"][idx, j]
    hit = generated[:, 0] == y[ids]
    copy, stop = hit.unbind(1)
    exact = copy & stop
    route = result["route"][idx, j]
    pairs = {}
    for i, name in enumerate(names[1:], 1):
        pair = generated[:, i]
        pairs[name] = dict(symbol_flips=int((generated[:, 0, 0] != pair[:, 0]).sum()),
                           symbol_both=int((copy & (pair[:, 0] == y[idx[:, i], 0])).sum()),
                           route_l1=float((route[:, 0]-route[:, i]).abs().sum(-1).mean()))
    return dict(key=int(match[:, 0].sum()), operation=int(match[:, 1].sum()), row=int(right.sum()),
                symbol=int(copy.sum()), symbol_only=int((copy & ~stop).sum()),
                stop_only=int((stop & ~copy).sum()), neither=int((~stop & ~copy).sum()),
                exact_right=int((right & exact).sum()), exact_missed=int((~right & exact).sum()),
                pairs=pairs)


def single(net, panel, device, prompt):
    bank, strata, _, controls, count = panel
    names, idx = strata["familiar"]
    x, y = records(bank, prompt)
    chunks = []
    for batch in x.split(32):
        result = infer(net, batch.to(device), None)
        chunks.append({k: v.cpu() for k, v in result.items()})
    result = {k: torch.cat([chunk[k] for chunk in chunks]) for k in chunks[0]}
    generated = result["outputs"][:, -1]
    blind = infer(net, torch.full_like(x[:1], MASK, device=device), None)["outputs"][0, -1].cpu()
    if prompt != ASK:
        constant, identity = y.clone(), y.clone()
        constant[:, 0], identity[:, 0] = 0, x[:, 0]
        controls = dict(constant=constant, identity=identity, solver=y)
    probes = dict(controls, blind=blind.expand_as(y), shifted=generated.roll(len(y)//count, 0))
    checks = {k: score(y[idx], v[idx], names)[0] for k, v in probes.items()}
    readings, flags = stages(result, y, bank[3], names, idx, True)
    for j, reading in enumerate(readings):
        reading["parts"] = identify(result, x, y, names, idx, j)
        if reading["parts"]["row"] != reading["native"][0]:
            raise ValueError("Native identification mismatch")
    correct = (generated == y).all(-1)
    located = result["route"][:, 1].argmax(-1) == bank[3][:, 0]
    original = idx[:, 0]
    return dict(stages=readings, groups=flags, controls=checks,
                block4=dict(right=int(located[original].sum()),
                            right_exact=int((located & correct)[original].sum()),
                            missed_exact=int((~located & correct)[original].sum()))), generated


def selection(panel, outputs):
    bank, strata, *_ = panel
    _, idx = strata["familiar"]
    destination, key = (records(bank, p)[1] for p in (29, 30))
    conflict = destination[:, 0] != key[:, 0]
    value = outputs[ASK].clone()
    value[:, 0] -= PAYLOAD
    agreement = (value == outputs[30]).all(-1) & (value[:, 1] == STOP) & value[:, 0].ge(0) & value[:, 0].lt(12)
    changed = outputs[29][:, 0] != outputs[30][:, 0]
    correct = (destination == outputs[29]).all(-1) & (key == outputs[30]).all(-1)
    ids = idx[:, 0]
    out = {}
    for name, mask in (("conflict", conflict), ("coincide", ~conflict)):
        rows = ids[mask[ids]]
        strict = correct[idx[mask[ids]]].all(1)
        out[name] = dict(n=len(rows), both=int(correct[rows].sum()), changed=int(changed[rows].sum()),
                         agree=int(agreement[rows].sum()), groups=strict.int().tolist())
    return out


def paths(panel, composed, outputs, prompt):
    """Join free calls on the exhaustive V census. Never look up a gold bridge."""
    bank, _, *_ = panel
    (x, op, y, _, _), strata, *_ = composed
    key, first = x[:, 0], x[:, 1]-12
    # Both censuses enumerate each table and its reordering consecutively.
    offset = torch.arange(len(x))//48*24
    left = offset+first*12+key
    if not torch.equal(bank[0][left], x):
        raise ValueError("First-call alignment failure")
    emitted = outputs[prompt][left]
    bridge = emitted[:, 0]-(PAYLOAD if prompt == ASK else 0)
    valid = (emitted[:, 1] == STOP) & (bridge >= 0) & (bridge < 12)
    first_hit = valid & (bridge == bank[2][left, 0]-PAYLOAD)
    result = {}
    for condition, second_key in (("free", bridge), ("shift", (bridge+1) % 12), ("original", key)):
        right = offset+(op-12)*12+second_key.clamp(0, 11)
        if (not torch.equal(bank[0][right, 2:], x[:, 2:])
                or not torch.equal(bank[0][right, 1], op)):
            raise ValueError("Second-call alignment failure")
        response = outputs[ASK][right].clone()
        if condition != "original":
            response[~valid] = MASK
        hit = (response == y).all(1)
        result[condition] = {}
        for name, (names, idx) in strata.items():
            original = idx[:, 0]
            row, _ = score(y[idx], response[idx], names)
            row.update(first=int(first_hit[original].sum()), valid=int(valid[original].sum()),
                       both=int((first_hit & hit)[original].sum()),
                       lost_after_first=int((first_hit & ~hit)[original].sum()),
                       groups=(first_hit & hit)[idx].all(1).int().tolist())
            result[condition][name] = row
    return result


@torch.inference_mode()
def probe(net, prepared, device, full):
    net.eval()
    singles, composed = prepared
    out = {}
    for split, panel in singles.items():
        scores, predictions = {}, {}
        for prompt in ((ASK, 29, 30) if full else (ASK,)):
            scores[str(prompt)], predictions[prompt] = single(net, panel, device, prompt)
        out[split] = dict(fields=scores)
        if full:
            out[split]["selection"] = selection(panel, predictions)
            out[split]["reuse"] = {str(p): paths(panel, composed[split], predictions, p) for p in (ASK, 30)}
    if full:
        for split, item in evaluate(net, composed, device, trace_dependency=True).items():
            out[split]["native"] = item
    return out
