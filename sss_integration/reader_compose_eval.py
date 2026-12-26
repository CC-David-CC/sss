"""Census of the four table/program strata. No evaluation examples enter updates."""

import torch
from torch.nn import functional as F

from sss.evidence_controls import score_groups
from sss.suites.ascii_school.reader_compose import (
    KEYS, OMIT, PROGRAMS, SINGLE, Request, program_set, shortcuts, views,
)
from sss.suites.ascii_school.structured_teaching import MASK, STOP
from .reader_compose import encode, take


def prepare(data, single, omitted=OMIT):
    """Materialize each operation once per table, row order and key."""
    sets = SINGLE if single else PROGRAMS
    out = {}
    for split, pairs in data.items():
        calls = [Request(table, key, ops) for pair in pairs for table in pair for ops in sets for key in KEYS]
        ids = {r: i for i, r in enumerate(calls)}
        if len(ids) != len(calls):
            raise ValueError("Repeated request")
        controls = [shortcuts(r) for r in calls]
        predictions = {k: torch.tensor([[s[k], STOP] for s in controls]) for k in controls[0]}
        strata = {}
        for name, programs in (("familiar", program_set(single, omitted)), ("omitted", (omitted,))):
            if single and name == "omitted":
                continue
            groups = [views(pair, key, ops) for pair in pairs for ops in programs for key in KEYS]
            indices = torch.tensor([[ids[r] for r in g.values()] for g in groups])
            strata[name] = (tuple(groups[0]), indices)
        forward = None if single else torch.tensor([[ids[Request(pair[0], key, op)] for op in ((0, 1), (1, 0))]
                                                   for pair in pairs for key in KEYS])
        bank = encode(calls, "cpu")
        if not torch.equal(bank[2], predictions["solver"]):
            raise ValueError("Changed oracle")
        out[split] = bank, strata, forward, predictions, len(pairs)
    return out


def score(y, output, names):
    def pack(t):
        return [[bytes(pair) for pair in row] for row in t.tolist()]

    relevant = [(0, i) for i, name in enumerate(names) if name in ("key", "first", "second")]
    nuisance = [(0, names.index(name)) for name in ("order", "alternative")]
    common = score_groups(pack(y), pack(output), relevant=relevant, nuisance=nuisance)
    hit = (output == y).all(-1)
    strict = hit.all(-1)
    if int(strict.sum()) != common["complete"]:
        raise ValueError("Strict mismatch")
    edits = {}
    for j, name in enumerate(names[1:], 1):
        edits[name] = dict(both=int((hit[:, 0] & hit[:, j]).sum()),
                           flips=int((output[:, 0] != output[:, j]).any(-1).sum()))
    return dict(exact=int(hit[:, 0].sum()), stop=int((output[:, 0, 1] == STOP).sum()), edits=edits,
                common=common, strict=int(strict.sum())), strict.int().tolist()


def ordering(y, response):
    same = (y[:, 0] == y[:, 1]).all(-1)
    flips = (response[:, 0] != response[:, 1]).any(-1)
    both = (response == y).all(-1).all(-1)
    return {name: dict(n=int(mask.sum()), flips=int((mask & flips).sum()), both=int((mask & both).sum()))
            for name, mask in (("equal", same), ("different", ~same))}


def infer(net, x, op):
    stages = net(x, op)
    logits = torch.stack([v[0][:, 0] for v in stages], 1)
    symbols = logits.argmax(-1)
    stops = torch.stack([net(x, op, symbols[:, j])[j][0][:, 1].argmax(-1) for j in range(len(stages))], 1)
    return dict(outputs=torch.stack((symbols, stops), -1), logits=logits,
                helper=torch.stack([v[1][:, :, 2].argmax(-1) for v in stages], 1),
                route=torch.stack([v[2] for v in stages], 1),
                state=torch.stack([v[3][:, -1] for v in stages], 1))


def stages(result, y, loc, names, idx, single):
    original = idx[:, 0]
    support = loc[original]
    repeated = (support[:, 0] == support[:, 1]) & (not single)
    rows = []
    for j in range(result["logits"].size(1)):
        outputs = result["outputs"][idx, j]
        logits = result["logits"][idx, j]
        states = result["state"][idx, j]
        route = result["route"][idx, j]
        top = route[:, 0].argmax(-1)
        helper = result["helper"][original, j]
        record, flags = score(y[idx], outputs, names)
        hit = (outputs[:, 0] == y[original]).all(-1)
        gold = y[original, :1]
        raw = logits[:, 0]
        margin = raw.gather(1, gold)-raw.scatter(1, gold, -torch.inf).amax(1, keepdim=True)
        record.update(margin=float(margin.mean()), loss=float(F.cross_entropy(raw, gold[:, 0])),
                      helper=(helper[:, None] == support).sum(0).tolist(),
                      native=(top[:, None] == support).sum(0).tolist(),
                      mass=route[:, 0].gather(1, support).mean(0).tolist(),
                      repeated=dict(n=int(repeated.sum()), exact=int((hit & repeated).sum())))
        for k, name in enumerate(names[1:], 1):
            edit = record["edits"][name]
            edit["state"] = float((states[:, 0]-states[:, k]).norm(dim=1).mean())
            edit["logits"] = float((raw-logits[:, k]).norm(dim=1).mean())
            if name in ("first", "second", "key"):
                ids = y[idx[:, [0, k]], 0]
                a, b = (logits[:, z].gather(1, ids) for z in (0, k))
                edit.update(before=float((a[:, 0]-a[:, 1]).mean()), after=float((b[:, 0]-b[:, 1]).mean()))
        rows.append(record)
    return rows, flags


def dependency(results, y, loc, original):
    """Separate a wrong first location from a second failure after a right first read."""
    correct = (results["outputs"][original, -1] == y[original]).all(-1)
    where = results["route"][original, 1:3].argmax(-1)
    out = {}
    for name, choices in (("native", where), ("helper", results["helper"][original, 1:3])):
        a, b = (choices == loc[original]).unbind(1)
        groups = {"first_miss": ~a, "second_miss": a & ~b, "both": a & b}
        out[name] = {k: dict(n=int(m.sum()), exact=int((m & correct).sum())) for k, m in groups.items()}
    return out


@torch.inference_mode()
def evaluate(net, prepared, device, size=32, *, trace_dependency=False):
    net.eval()
    out = {}
    for split, (bank, strata, forward, controls, n) in prepared.items():
        _, op, y, loc, _ = bank
        chunks = []
        for start in range(0, len(y), size):
            x, instr, *_ = take(bank, slice(start, start+size))
            result = infer(net, x.to(device), None if instr is None else instr.to(device))
            chunks.append({k: v.cpu() for k, v in result.items()})
        results = {k: torch.cat([r[k] for r in chunks]) for k in chunks[0]}
        generated = results["outputs"][:, -1]
        masked = torch.full_like(bank[0][:1], MASK, device=device)
        blind_op = None if op is None else torch.full_like(op[:1], MASK, device=device)
        blind = infer(net, masked, blind_op)["outputs"][0, -1].cpu().expand_as(generated)
        negatives = dict(controls, blind=blind, shifted=generated.roll(len(y)//n, 0))
        block = dict(calls=len(y), cells={})
        for name, (names, idx) in strata.items():
            rows, flags = stages(results, y, loc, names, idx, op is None)
            probes = {k: score(y[idx], p[idx], names)[0] for k, p in negatives.items()}
            block["cells"][name] = dict(stages=rows, groups=flags, controls=probes)
            if trace_dependency:
                block["cells"][name]["dependency"] = dependency(results, y, loc, idx[:, 0])
        if forward is not None:
            block["order"] = ordering(y[forward], generated[forward])
        out[split] = block
    return out
