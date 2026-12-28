"""Join frozen single calls on unchanged tables. Keep stopped paths and finals distinct."""

from itertools import combinations

import torch

from sss.suites.ascii_school.reader_key_rank import KEYS, POSITIONS, census, require
from sss.suites.ascii_school.structured_teaching import MASK, PAYLOAD, STOP
from .reader_compose import encode
from .reader_compose_eval import score
from .reader_route_exchange import programs
from .reader_substeps_keys import paired


def bind(pairs, single, composed):
    """Check order, instruction, oracle and both supports before indexing either bank."""
    singles, wires = census(pairs)
    for calls, panel in ((singles, single), (wires, composed)):
        expected = encode([entry[0] for entry in calls], "cpu")
        require(all((a is b is None) or (a is not None and b is not None and torch.equal(a, b))
                    for a, b in zip(expected, panel[0], strict=True)), "Different request census")
    right, wrong = torch.tensor([e[1:] for e in singles]).T
    left, base, true, swap = torch.tensor([e[1:] for e in wires]).T
    return (right, wrong), (left, base, true, swap)


def pass_key(value, base, true, symbol, stopped, *, toggle=False):
    """Only accepted keys enter the caller. A caller toggle never regenerates the stop."""
    valid = (symbol >= 0) & (symbol < len(KEYS)) & stopped
    passed = symbol ^ 1 if toggle else symbol
    # An out-of-range index must never address another operation or table.
    index = base+passed.clamp(0, len(KEYS)-1)
    response = value[index].clone()
    response[~valid] = MASK
    first = valid & (index == true)
    return response, valid, first


def callers(value, decoded, links):
    left, base, true, swap = links
    yield "value", pass_key(value, base, true, value[left, 0]-PAYLOAD, value[left, 1] == STOP)
    for pos in POSITIONS:
        for mode in ("full", "keys"):
            symbol, stop = decoded[pos][mode][left].T
            if mode == "keys":
                require(bool(((symbol >= 0) & (symbol < len(KEYS))).all()), "Non-key restriction")
            yield pos+"_"+mode, pass_key(value, base, true, symbol, stop == STOP)
            if mode == "keys" and pos == "self":
                yield "toggled", pass_key(value, base, true, symbol, stop == STOP, toggle=True)
    for name, index in (("true", true), ("swap", swap)):
        yield name, (value[index], torch.ones_like(index, dtype=torch.bool), index == true)


def joint(item, value, target, support, links, original):
    """Histogram bits from high to low: row, restricted key, stop, second answer at that key."""
    left, base, true, _ = links
    i = left[original]
    symbol, stop = item["keys"][i].T
    j = base[original]+symbol
    # Intentionally look at the independent second call even when the first stop fails.
    row = item["rank"][i] == support[original, 0]
    hit = (value[j] == target[original]).all(-1)
    correct = j == true[original]
    code = 8*row+4*correct+2*(stop == STOP)+hit
    return torch.bincount(code, minlength=16).tolist()


def paths(single, composed, links, value, decoded):
    """Return aggregates and private paired membership for later same-start comparisons."""
    bank, strata = composed[:2]
    _, _, target, support, _ = bank
    left, base, true, swap = links
    gold = single[0][2]
    require(value.shape == gold.shape and torch.equal(gold[true], target)
            and bool((gold[swap, 0] != target[:, 0]).all())
            and torch.equal(true-base, gold[left, 0]-PAYLOAD)
            and torch.equal(swap-base, (true-base) ^ 1), "Wrong call binding")
    conditions = dict(callers(value, decoded, links))
    results, memberships = {}, {}
    for name, names, idx in programs(bank, strata):
        original = idx[:, 0]
        arms, masks, hist = {}, {}, {}
        for mode, (response, valid, first) in conditions.items():
            hit = (response == target).all(-1)
            complete = (first & hit)[idx]
            record, _ = score(target[idx], response[idx], names)
            masks[mode] = dict(original=complete[:, 0], strict=complete.all(1))
            record.update(n=len(original), valid=int(valid[original].sum()),
                          first=int(first[original].sum()), both=int(complete[:, 0].sum()),
                          final_only=int((hit & ~first)[original].sum()),
                          path_strict=int(complete.all(1).sum()),
                          follows_swap=int((response[original] == gold[swap[original]]).all(-1).sum()))
            for i, edit in enumerate(names[1:], 1):
                record["edits"][edit]["path_both"] = int((complete[:, 0] & complete[:, i]).sum())
                accepted = valid[original] & valid[idx[:, i]]
                flip = (response[original] != response[idx[:, i]]).any(-1)
                record["edits"][edit].update(accepted=int(accepted.sum()),
                                               accepted_flips=int((accepted & flip).sum()))
            arms[mode] = record
        for pos in POSITIONS:
            hist[pos] = joint(decoded[pos], value, target, support, links, original)
            require(sum(hist[pos]) == len(original) and
                    hist[pos][7]+hist[pos][15] == arms[pos+"_keys"]["both"], "Wrong joint counts")
        changes = {a+"_to_"+b: {k: paired(v, masks[b][k]) for k, v in masks[a].items()}
                   for a, b in combinations(masks, 2)}
        results[name] = dict(arms=arms, joint=hist, changes=changes)
        memberships[name] = {m: {k: v.int().tolist() for k, v in item.items()}
                             for m, item in masks.items()}
    return results, memberships
