"""Read-only paired development measurements for the two structured learners."""

import torch
from torch.nn import functional as F

from sss.evidence_controls import score_groups
from sss.suites.ascii_school.structured_teaching import MASK, RELEVANT, STOP
from .structured_teaching import batch


def behavior(outputs, truth):
    y = outputs["original"]
    target = truth["original"]
    hit = (y == target).all(-1)
    all_ok = hit.clone()
    edits = {}
    for name, z in outputs.items():
        if name == "original":
            continue
        relevant = name in RELEVANT
        if not ((truth[name] != target).any(-1) == relevant).all():
            raise ValueError("Changed oracle convention")
        correct = (z == truth[name]).all(-1)
        flips = (y != z).any(-1)
        both = hit & correct
        if (both & (flips != relevant)).any():
            raise ValueError("Impossible paired result")
        edits[name] = dict(both=int(both.sum()), flips=int(flips.sum()), correct=int(correct.sum()))
        all_ok &= correct
    names = ("original", *edits)
    def pack(data):
        return [[bytes(tokens) for tokens in group] for group in
                torch.stack([data[k] for k in names], dim=1).tolist()]
    common = score_groups(pack(truth), pack(outputs),
                          relevant=[(0, names.index(k)) for k in edits if k in RELEVANT],
                          nuisance=[(0, names.index(k)) for k in edits if k not in RELEVANT])
    if common["complete"] != int(all_ok.sum()):
        raise ValueError("Whole-answer scoring disagreement")
    return dict(count=len(y), exact=int(hit.sum()), groups=int(all_ok.sum()), edits=edits, common=common,
                stop=int((y[:, 1] == STOP).sum()), unique=len(y.unique(dim=0)))


def controls(truth):
    constant = {k: truth["original"][0:1].expand_as(y) for k, y in truth.items()}
    wrong = {k: torch.stack((y[:, 0].roll(1), y[:, 1]), 1) for k, y in truth.items()}
    dynamic = {k: torch.stack(((y[:, 0]-14+1) % 12+14, y[:, 1]), 1) for k, y in truth.items()}
    out = {name: behavior(data, truth) for name, data in
           (("oracle", truth), ("constant", constant), ("permutation", wrong), ("dynamic_wrong", dynamic))}
    if (out["oracle"]["groups"] != len(truth["original"]) or out["constant"]["groups"]
            or out["dynamic_wrong"]["groups"] or not out["dynamic_wrong"]["edits"]["needed"]["flips"]):
        raise ValueError("Broken behavioral detector")
    return out


def traces(net, tokens, targets):
    # Measure answer gradients at each stage in the *same* free input state.
    stages = net(tokens)
    logits = torch.stack([row[0][:, 0] for row in stages], 1)
    states = [row[3] for row in stages]
    loss = F.cross_entropy(logits[:, -1], targets[:, 0], reduction="sum")
    grads = torch.autograd.grad(loss, states)
    with torch.no_grad():
        first = logits.argmax(-1)
        # Decode the second token from each stage's own generated first token.
        stops = torch.stack([net(tokens, first[:, j])[j][0][:, 1].argmax(-1)
                             for j in range(len(stages))], 1)
        return dict(outputs=torch.stack((first, stops), 2), logits=logits.detach(),
                    state=torch.stack([h[:, -1] for h in states], 1).detach(),
                    route=torch.stack([row[2] for row in stages], 1).detach(),
                    credit=torch.stack([g[:, -1] for g in grads], 1))


def observe(net, groups, device):
    net.eval()
    feats, truth, inputs = {}, {}, {}
    for name in groups[0]:
        x, y, support, _ = batch([g[name] for g in groups], device)
        truth[name] = y.cpu()
        inputs[name] = x, y, support
        parts = [traces(net, x[i:i+8], y[i:i+8]) for i in range(0, len(x), 8)]
        feats[name] = {k: torch.cat([p[k].cpu() for p in parts]) for k in parts[0]}
    original = feats["original"]
    x, y, support = inputs["original"]
    result = []
    for j in range(original["outputs"].size(1)):
        outputs = {name: f["outputs"][:, j] for name, f in feats.items()}
        row = behavior(outputs, truth)
        route = original["route"][:, j]
        row["top_row"] = int((route.argmax(-1) == support.cpu()).sum())
        row["support_mass"] = float(route.gather(1, support[:, None].cpu()).mean())
        row["loss"] = float(F.cross_entropy(original["logits"][:, j], truth["original"][:, 0]))
        for name, edit in row["edits"].items():
            for key in ("logits", "state", "credit"):
                edit[key] = float((original[key][:, j]-feats[name][key][:, j]).norm(dim=-1).mean())
            # Align route weights by source and relation for reordered records.
            old_route = route
            new_route = feats[name]["route"][:, j]
            if name == "order":
                lookup = [{r[:2]: i for i, r in enumerate(g[name].rows)} for g in groups]
                idx = [[d[r[:2]] for r in g["original"].rows] for d, g in zip(lookup, groups, strict=True)]
                new_route = new_route.gather(1, torch.tensor(idx))
            edit["route_l1"] = float((old_route-new_route).abs().sum(-1).mean())
            if name in RELEVANT:
                def margin(data):
                    scores = data["logits"][:, j]
                    ids = torch.arange(len(scores))
                    return scores[ids, truth["original"][:, 0]]-scores[ids, truth[name][:, 0]]
                a, b = margin(original), margin(feats[name])
                edit.update(before=float(a.mean()), after=float(b.mean()), directional=int(((a > 0) & (b < 0)).sum()))
        result.append(row)

    @torch.no_grad()
    def decode(data, patch):
        outs = []
        for i in range(0, len(data), 8):
            args = {} if patch is None else dict(patch=patch[i:i+8])
            tok = data[i:i+8]
            a = net(tok, **args)[-1][0][:, 0].argmax(-1)
            b = net(tok, a, **args)[-1][0][:, 1].argmax(-1)
            outs.append(torch.stack((a, b), 1).cpu())
        return torch.cat(outs)

    n = (x.size(1)-3)//4
    correct = F.one_hot(support, n).float()
    patches = {"closed": torch.zeros_like(correct), "uniform": torch.ones_like(correct)/n, "support": correct}
    if n > 1:
        patches["wrong"] = correct.roll(1, 1)
    neutral = {}
    for kind in ("blind", "permuted"):
        preds = {}
        for name, (tokens, _, _) in inputs.items():
            modified = tokens.clone()
            if kind == "blind":
                modified[:, :-1] = MASK
            else:
                modified[:, 2:-1] = tokens[:, 2:-1].roll(1, 0)
            preds[name] = decode(modified, None)
        neutral[kind] = behavior(preds, truth)
    if neutral["blind"]["groups"] or neutral["blind"]["unique"] != 1:
        raise ValueError("Input-blind control mismatch")
    old = (original["outputs"][:, -1] == truth["original"]).all(-1)
    overrides = {}
    for kind, patch in patches.items():
        new = (decode(x, patch) == truth["original"]).all(-1)
        overrides[kind] = dict(exact=int(new.sum()), rescued=int((new & ~old).sum()), lost=int((~new & old).sum()))
    return dict(stages=result, controls=controls(truth), negative=neutral, patches=overrides,
                correct=old.int().tolist(), groups=torch.stack([
                    (v["outputs"][:, -1] == truth[k]).all(-1) for k, v in feats.items()
                ]).all(0).int().tolist())
