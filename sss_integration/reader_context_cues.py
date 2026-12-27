"""Locality and the hidden-relation contrasts. No training on probe labels."""

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_context_cues import (
    DEPTHS, EARLY, MASK, SCHEMA, bank, design, exposure,
)
from .reader_compose import encode
from .reader_context import predict


def setup(config, arm, practice, batches, device):
    """Shift indices into the matching hidden copy without changing any supervision."""
    plans = bank()
    hide = exposure(config["seed"], arm)
    config.update(schema=SCHEMA, cell="local-"+arm, cue=design(config["seed"], arm, hide, plans))
    x, ops, *targets = encode(practice, device)
    if ops is not None or len(x) != 1536:
        raise ValueError("Wrong training examples")
    dual = torch.cat((x, x))
    dual[len(x):, 1] = MASK
    switched = batches+torch.tensor(hide[:len(batches)], device=device)[:, None]*len(x)
    data = (dual, None, *(torch.cat((v, v)) for v in targets))
    if config["mini"]:
        plans = {k: cases[:2] for k, cases in plans.items()}
    return plans, data, switched


def batch(cases, depth, mode, device):
    """A final masked instruction. Earlier answers occupy the previous-symbol slot."""
    if mode not in ("latent", "labels", "no_answers", "blocked", "reverse"):
        raise ValueError("Unknown intervention")
    requests = [r for case in cases for r in case.bank(depth, mode == "reverse")]
    x, ops, y, _, _ = encode(requests, device)
    width = depth+1
    if mode == "labels":
        x[depth::width, 1] = MASK
    else:
        x[:, 1] = MASK
    tokens = x.view(len(cases), 3, width, -1)
    values = y.view(len(cases), 3, width, 2)
    if (not (tokens[:, :, -1] == tokens[:, :1, -1]).all()
            or not torch.equal(values[:, 0, :-1], values[:, 1, :-1])
            or not torch.equal(values[:, 1, -1], values[:, 2, -1])
            or (values[:, 0, -1, 0] == values[:, 1, -1, 0]).any()
            or (mode != "labels" and not torch.equal(tokens[:, 0], tokens[:, 2]))):
        raise ValueError("Unmatched serialized contrast")
    if mode == "no_answers":
        values[:, :, :-1, 0] = MASK
    return x, ops, y, None, None


def transitions(a, b):
    if a.shape != b.shape or a.dtype != torch.bool or b.dtype != torch.bool:
        raise ValueError("Changed comparison population")
    return dict(kept=int((a & b).sum()), gained=int((~a & b).sum()),
                lost=int((a & ~b).sum()), neither=int((~a & ~b).sum()))


def score(pred, logp, expected):
    """The U,V and U,W pairs have equal weight at the table level."""
    n = len(pred)//3
    guesses, truth = pred.view(n, 3, 2), expected.reshape(n, 3, 2)
    u, v, w = (guesses == truth).all(2).unbind(1)
    uv, uw = (guesses[:, 0] != guesses[:, 1]).any(1), (guesses[:, 0] != guesses[:, 2]).any(1)
    answer = guesses[:, 0]
    swapped = (answer == truth[:, 1]).all(1) & (guesses[:, 1] == truth[:, 0]).all(1)
    nll = F.nll_loss(logp, expected[:, 0], reduction="none").view(n, 3)[:, :2]
    stats = dict(tables=n, anchor=int(u.sum()), answers=int(v.sum()), keys=int(w.sum()),
                 shared_answers=int((u & v).sum()), shared_keys=int((u & w).sum()),
                 answers_changed=int(uv.sum()), keys_changed=int(uw.sum()), swapped=int(swapped.sum()),
                 stops=int((guesses[:, :2, 1] == truth[:, :2, 1]).sum()),
                 strict=int((u & v & w).sum()), nll=float(nll.mean()))
    return stats, (u & v & w).cpu()


@torch.inference_mode()
def evaluate(net, plans, device, earlier=None, *, final=False):
    records, flags = {}, {}

    def read(name, source, depth, mode="latent"):
        data = batch(plans[source], depth, mode, device)
        pred, logp = predict(net, data, depth+1, local=True, blocked=mode == "blocked")
        target = data[2][depth::depth+1]
        row, hits = score(pred, logp, target)
        if (mode == "blocked" or not depth) and (row["answers_changed"] or row["keys_changed"]):
            raise ValueError("Read through a hidden prefix")
        if mode == "no_answers" and row["keys_changed"]:
            raise ValueError("Read a hidden answer")
        records[name], flags[name] = row, hits

    for d in DEPTHS if final else EARLY:
        read(str(d), "same", d)
    if final:
        for d in DEPTHS[1:]:
            read(f"other{d}", "other", d)
        for name in ("blocked", "reverse", "no_answers", "labels"):
            read(name, "same", 7, name)
    for key, item in records.items():
        if key not in ("0", "1"):
            item["vs_one"] = transitions(flags["1"], flags[key])
    if earlier is not None:
        records["7"]["vs_previous"] = transitions(earlier, flags["7"])
    return records, flags["7"]
