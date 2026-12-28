"""Replay one predeclared panel and join the two calls on CPU."""

import torch

from sss.suites.ascii_school.reader_key_rank import POSITIONS, beats_controls, require
from sss.suites.ascii_school.structured_teaching import ASK, PAYLOAD, STOP
from .reader_key_decode import decode, statistics
from .reader_key_paths import bind, paths
from .reader_substeps_eval import records, single


def batches(net, device, x, right, wrong):
    """Match the original 32-request chunks, including the final short fixture chunk."""
    chunks = []
    for start in range(0, len(x), 32):
        s = slice(start, start+32)
        part = decode(net, x[s].to(device), right[s], wrong[s])
        chunks.append({p: {k: t.cpu() for k, t in part[p].items()} for p in POSITIONS})
    return {p: {k: torch.cat([c[p][k] for c in chunks]) for k in chunks[0][p]} for p in POSITIONS}


def operation(indices, decoded, key, right, value, destination):
    gold = key[indices, 0]
    translated = value[indices, 0]-PAYLOAD
    stopped = value[indices, 1] == STOP
    out = dict(value=dict(symbol=int((translated == gold).sum()), stop=int(stopped.sum()),
                          exact=int(((translated == gold) & stopped).sum())))
    conflict = destination[indices, 0] != gold
    for pos, item in decoded.items():
        subset = {k: v[indices] for k, v in item.items()}
        row = statistics(subset, gold, right[indices])
        row["beats_symbol"] = beats_controls(row["n"], row["keys"]["correct"], row["shifted"])
        row["beats_stopped"] = beats_controls(row["n"], row["keys"]["exact"], row["shifted_stopped"])
        row["conflict"] = dict(n=int(conflict.sum()))
        for mode in ("keys", "full"):
            symbol, stop = subset[mode].T
            accepted = (stop == STOP) & conflict
            row["conflict"][mode] = dict(key=int((accepted & (symbol == gold)).sum()),
                                         destination=int((accepted & (symbol == destination[indices, 0])).sum()))
        out[pos] = row
    return out


@torch.inference_mode()
def diagnose(net, device, pairs, singles, composed, expected):
    """Run only after the complete native probe has matched the frozen receipt."""
    (right, wrong), links = bind(pairs, singles, composed)
    generated = {}
    for prompt in (ASK, 30):
        scores, response = single(net, singles, device, prompt)
        require(scores == expected["fields"][str(prompt)], "Single-call replay drift")
        generated[prompt] = response.cpu()
    bank, strata = singles[:2]
    x, key = records(bank, 30)
    _, destination = records(bank, 29)
    decoded = batches(net, device, x, right, wrong)
    require(torch.equal(decoded["self"]["full"], generated[30]), "Free key replay drift")
    originals = strata["familiar"][1][:, 0]
    by_op = {}
    for index, name in enumerate(("A", "B"), 12):
        ids = originals[x[originals, 1] == index]
        require(len(ids) == 12*len(pairs), "Wrong operation count")
        by_op[name] = operation(ids, decoded, key, right, generated[ASK], destination)
    results, masks = paths(singles, composed, links, generated[ASK], decoded)
    for p, mode in ((ASK, "value"), (30, "self_full")):
        old = expected["reuse"][str(p)]["free"]["omitted"]
        new = results["BA"]["arms"][mode]
        require(masks["BA"][mode]["strict"] == old["groups"]
                and all(new[k] == old[k] for k in ("first", "valid", "both", "exact", "strict", "common"))
                and all(all(new["edits"][e][k] == v for k, v in edit.items())
                        for e, edit in old["edits"].items()), "Free BA path drift")
    return dict(operations=by_op, programs=results), masks
