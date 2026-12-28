"""Observe an early switch using only existing self reads and a table census."""

from copy import deepcopy

import torch

from sss.suites.ascii_school.reader_key_rank import KEYS, require
from sss.suites.ascii_school.reader_switch_early import ARMS
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_compose_eval import score
from .reader_key_panel import operation
from .reader_key_paths import bind, joint, pass_key
from .reader_route_exchange import programs
from .reader_substeps_eval import prepare_tests, records
from .reader_substeps_keys import paired
from .reader_substeps_order import rng_pins


def prepare_sample(sample):
    singles, composed = prepare_tests(sample)
    out = {}
    for split, pairs in sample.items():
        one, two = singles[split], composed[split]
        (right, _), links = bind(pairs, one, two)
        bank, strata = one[:2]
        x, key = records(bank, 30)
        _, dest = records(bank, 29)
        require(len(x) % 32 == 0, "Partial probe chunk")
        out[split] = (bank[0], x, key, dest, right, strata["familiar"][1][:, 0], links, two)
    return out


def decode(net, values, keys, device):
    def emit(x, restricted):
        stages = net(x)
        logits = stages[-1][0][:, 0]
        route = stages[1][2]
        require(logits.shape == (32, 32) and torch.isfinite(logits).all()
                and torch.isfinite(route).all(), "Invalid logits or route")

        def stopped(symbol):
            output = net(x, previous=symbol)[-1][0][:, 1]
            require(torch.isfinite(output).all(), "Invalid stop")
            return torch.stack((symbol, output.argmax(-1)), 1).cpu()

        full = stopped(logits.argmax(-1))
        result = dict(full=full, rank=route.argmax(-1).cpu())
        if restricted:
            chosen = stopped(logits[:, :len(KEYS)].argmax(-1))
            same = full[:, 0] < len(KEYS)
            require(torch.equal(full[same], chosen[same]), "Same first token changed stop")
            result.update(keys=chosen, logits=logits.cpu())
        return result

    def chunks(x, restrict):
        items = [emit(part.to(device), restrict) for part in x.split(32)]
        return {k: torch.cat([r[k] for r in items]) for k in items[0]}

    return chunks(values, False), chunks(keys, True)


def callers(value, decoded, links):
    left, base, true, swap = links
    full, restricted = decoded["full"][left], decoded["keys"][left]
    yield "value", pass_key(value, base, true, value[left, 0]-PAYLOAD, value[left, 1] == STOP)
    yield "self_full", pass_key(value, base, true, full[:, 0], full[:, 1] == STOP)
    for name, toggle in (("self_keys", False), ("toggled", True)):
        yield name, pass_key(value, base, true, restricted[:, 0], restricted[:, 1] == STOP, toggle=toggle)
    for name, idx in (("true", true), ("swap", swap)):
        yield name, (value[idx], torch.ones_like(idx, dtype=torch.bool), idx == true)


def summarize(bank, strata, value, decoded, links, previous):
    target, support = bank[2:4]
    arms = dict(callers(value, decoded, links))
    require(tuple(arms) == ARMS, "Wrong controls")
    result, masks = {}, {}
    for name, names, idx in programs(bank, strata):
        original = idx[:, 0]
        data, flags = {}, {}
        for mode, (answer, valid, first) in arms.items():
            hit = (answer == target).all(1)
            path = (hit & first)[idx]
            passed = dict(original=path[:, 0], strict=path.all(1))
            flags[mode] = passed
            record, _ = score(target[idx], answer[idx], names)
            record.update(n=len(original), first=int(first[original].sum()),
                          valid=int(valid[original].sum()), both=int(passed["original"].sum()),
                          path_strict=int(passed["strict"].sum()), final_only=int((hit & ~first)[original].sum()))
            for j, edit in enumerate(names[1:], 1):
                accepted = valid[original] & valid[idx[:, j]]
                flip = (answer[original] != answer[idx[:, j]]).any(1)
                record["edits"][edit].update(path_both=int((path[:, 0] & path[:, j]).sum()),
                                              accepted=int(accepted.sum()),
                                              accepted_flips=int((accepted & flip).sum()))
            if previous is not None:
                record["change"] = {k: paired(previous[name][mode][k], v) for k, v in passed.items()}
            data[mode] = record
        hist = joint(decoded, value, target, support, links, original)
        require(hist[7]+hist[15] == data["self_keys"]["both"], "Wrong handoff")
        result[name] = dict(arms=data, joint=hist)
        masks[name] = flags
    return result, masks


def panel(net, sample, device, previous, *, first_hits=None):
    values, keys, gold, dest, right, original, links, composed = sample
    val, decoded = decode(net, values, keys, device)
    value = val["full"]
    ops = {}
    for op, name in enumerate(("A", "B"), 12):
        idx = original[keys[original, 1] == op]
        if first_hits is not None:
            first_hits[name] = (decoded["full"][idx] == gold[idx]).all(1)
        item = operation(idx, {"self": decoded}, gold, right, value, dest)
        item["value"].update(row=int((val["rank"][idx] == right[idx]).sum()),
                             in_range=int(((value[idx, 0] >= PAYLOAD) &
                                           (value[idx, 0] < PAYLOAD+len(KEYS))).sum()))
        item["identity"] = int((keys[idx, 0] == gold[idx, 0]).sum())
        ops[name] = item
    paths, masks = summarize(*composed[:2], value, decoded, links, previous)
    return dict(operations=ops, programs=paths), masks


@torch.inference_mode()
def observe(net, opt, prepared, device, previous):
    """Retain only adjacent membership vectors in process. Never use them in updates."""
    training = net.training
    pin, saved, states = identity(net), deepcopy(opt.state_dict()), rng_pins(device)
    scores, masks = {}, {}
    try:
        net.eval()
        for split, sample in prepared.items():
            scores[split], masks[split] = panel(net, sample, device, previous.get(split))
    finally:
        net.train(training)
    require(identity(net) == pin and all(p.grad is None for p in net.parameters())
            and full_match(saved, opt.state_dict()) and rng_pins(device) == states,
            "Probe changed model, optimizer or random state")
    return pin, scores, masks
