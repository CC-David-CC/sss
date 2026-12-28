"""Decode the same prompt with a full or key-only first symbol and a free stop."""

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_key_rank import KEYS, POSITIONS, require
from sss.suites.ascii_school.structured_teaching import STOP
from .reader_route_exchange import exchange


def replay_inputs(x, saved, right, wrong):
    """Exchange captures on CPU. Restore both passes to the reader device once."""
    return torch.stack(saved).to(x.device), right.to(x.device), wrong.to(x.device)


def generate(net, x, weights, restricted, capture=None):
    """Use two forward passes even when a restricted choice equals the free one."""
    with exchange(net, weights, capture):
        first = net(x)
        logits = first[-1][0][:, 0]
        # argmax returns the first maximum. Key IDs are the first 12 vocabulary entries.
        ids = (logits[:, :len(KEYS)] if restricted else logits).argmax(-1)
        stop = net(x, previous=ids)[-1][0][:, 1]
    return logits, first[1][2], stop, torch.stack((ids, stop.argmax(-1)), 1)


@torch.inference_mode()
def decode(net, x, right, wrong):
    """Restrict only the output alphabet. Supply positions in separate conditions."""
    require(x.shape == (len(x), 99) and bool((x[:, -1] == 30).all())
            and right.shape == wrong.shape == x.shape[:1],
            "Bad key prompt or row controls")
    saved = []
    original = generate(net, x, None, False, saved)
    weights, right, wrong = replay_inputs(x, saved, right, wrong)
    require(bool((right != wrong).all()), "Identical row controls")
    require(weights.shape[:2] == (2, len(x)) and weights.size(-1) == 24, "Wrong capture")
    result = {}
    for pos in POSITIONS:
        w = weights
        if pos != "self":
            idx = right if pos == "row" else wrong
            w = F.one_hot(idx, 24).to(weights.dtype)[None, :, None, :].expand_as(weights)
        logits, route, stop, full = generate(net, x, w, False)
        if pos == "self":
            require(all(torch.equal(a, b) for a, b in zip(original, (logits, route, stop, full))),
                    "Sham changed native results")
        else:
            require(torch.equal(route.argmax(-1), idx), "Incorrect supplied row")
        repeated, reroute, new_stop, keys = generate(net, x, w, True)
        require(torch.equal(logits, repeated) and torch.equal(route, reroute)
                and logits.shape == stop.shape == new_stop.shape == (len(x), 32)
                and all(bool(torch.isfinite(t).all()) for t in (logits, route, stop, new_stop)),
                "Different or invalid first pass")
        same = full[:, 0] < len(KEYS)
        require(torch.equal(full[same], keys[same]) and torch.equal(stop[same], new_stop[same]),
                "Regenerated stop drift on unchanged symbols")
        result[pos] = dict(logits=logits, rank=route.argmax(-1), full=full, keys=keys)
    return result


def statistics(item, gold, row):
    """Score original requests of one operation. Shift the label without re-decoding."""
    logits = item["logits"]
    gold, row = gold.to(logits.device), row.to(logits.device)
    full, keys = item["full"], item["keys"]
    n = len(gold)
    require(n > 0 and gold.shape == row.shape == item["rank"].shape == (n,)
            and logits.shape == (n, 32) and full.shape == keys.shape == (n, 2)
            and bool(torch.isfinite(logits).all())
            and torch.equal(full[:, 0], logits.argmax(-1))
            and torch.equal(keys[:, 0], logits[:, :len(KEYS)].argmax(-1))
            and torch.equal(gold.sort().values, torch.arange(len(KEYS), device=gold.device)
                            .repeat_interleave(n//len(KEYS))), "Invalid key census")
    legal = logits[:, :len(KEYS)]
    true = legal.gather(1, gold[:, None]).squeeze(1)
    rival = legal.scatter(1, gold[:, None], -torch.inf).amax(-1)
    best = legal.amax(-1)
    outside = logits[:, len(KEYS):].amax(-1)
    wrong = keys[:, 0] == (gold ^ 1)
    result = dict(n=n, fixed=int((gold == 0).sum()), shifted=int(wrong.sum()),
                  shifted_stopped=int((wrong & (keys[:, 1] == STOP)).sum()),
                  row=int((item["rank"] == row).sum()),
                  key_ties=int(((legal == best[:, None]).sum(-1) > 1).sum()),
                  type_ties=int((best == outside).sum()),
                  identity_margin=float((true-rival).double().mean()),
                  type_margin=float((best-outside).double().mean()))
    for name, response in (("full", full), ("keys", keys)):
        hit = response[:, 0] == gold
        stopped = response[:, 1] == STOP
        result[name] = dict(in_range=int((response[:, 0] < len(KEYS)).sum()),
                            correct=int(hit.sum()), stop=int(stopped.sum()),
                            exact=int((hit & stopped).sum()))
    return result
