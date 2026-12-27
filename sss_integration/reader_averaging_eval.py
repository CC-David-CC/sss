"""Final-block, free-running probes for the grouped averaging screen."""

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_averaging import variants
from sss.suites.ascii_school.reader_averaging_study import evaluation_names
from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, Request
from sss.suites.ascii_school.structured_teaching import ASK, PAYLOAD
from .reader_compose import encode
from .reader_substeps_eval import prepare_tests, records


def prepare(data):
    """Keep the original evaluation indices. Add an independent naming edit."""
    singles, chains = prepare_tests(data)
    extra, pins = {}, {}
    for split, tables in data.items():
        cases, maps = [], evaluation_names(split, len(tables))
        for pair, mapping in zip(tables, maps, strict=True):
            _, renamed = variants(pair, mapping)
            cases.extend(Request(renamed, mapping[k], ops) for ops in PROGRAMS for k in KEYS)
        extra[split] = encode(cases, "cpu")
        pins[split] = digest(maps)
        original = chains[split][0][2].view(len(tables), 2, 48, 2)[:, 0, :, 0]
        expected = torch.gather(torch.tensor(maps), 1, original-PAYLOAD)+PAYLOAD
        if not torch.equal(expected.flatten(), extra[split][2][:, 0]):
            raise ValueError("Renaming changed the oracle")
    return (singles, chains, extra), digest(pins)


@torch.inference_mode()
def stopped(net, x, op, y, device):
    """Same final block as reader_compose_eval.infer, without other stage decodes."""
    net.eval()
    emitted, ce = [], []
    for start in range(0, len(x), 32):
        span = slice(start, start+32)
        prompts = x[span].to(device)
        ops = op[span].to(device) if op is not None else None
        logits = net(prompts, ops)[-1][0][:, 0]
        symbol = logits.argmax(-1)
        stop = net(prompts, ops, symbol)[-1][0][:, 1].argmax(-1)
        emitted.append(torch.stack((symbol, stop), 1))
        ce.append(F.cross_entropy(logits, y[span, 0].to(device), reduction="none"))
    return torch.cat(emitted).cpu(), torch.cat(ce).cpu()


def changes(prior, current):
    if prior.shape != current.shape or prior.dtype != torch.bool or current.dtype != torch.bool:
        raise ValueError("Changed observation set")
    return dict(kept=int((prior & current).sum()), lost=int((prior & ~current).sum()),
                gained=int((~prior & current).sum()), neither=int((~prior & ~current).sum()))


def summarize(generated, target, loss, strata, extra=None):
    names, ids = strata
    right = (generated == target).all(-1)[ids]
    base = right[:, 0]
    flags = dict(exact=base, strict=right.all(1))
    for name in ("order", "key"):
        j = names.index(name)
        if name == "order" and not torch.equal(target[ids[:, 0]], target[ids[:, j]]):
            raise ValueError("Reordering changed a label")
        if name == "key" and (target[ids[:, 0], 0] == target[ids[:, j], 0]).any():
            raise ValueError("Key intervention did not change the answer")
        flags[name] = base & right[:, j]
    if extra is not None:
        # Each original table is followed by its reordered copy in the main
        # bank. The independent naming edit applies to originals only.
        original = ids[:, 0]
        if (original % 96 >= 48).any():
            raise ValueError("Expected an original table")
        flags["renamed"] = base & extra[original//96*48+original%48]
    return flags, float(loss[ids[:, 0]].mean())


@torch.inference_mode()
def evaluate(net, prepared, device, prior=None, source=None):
    one, two, renamed = prepared
    flags, out = {}, {}

    def observe(split, name, pred, targets, losses, stratum, named=None):
        key = f"{split}/{name}"
        current, nll = summarize(pred, targets, losses, stratum, named)
        row = dict(n=len(current["exact"]), symbol_nll=nll,
                   count={k: int(v.sum()) for k, v in current.items()})
        if prior is not None:
            if set(prior[key]) != set(current):
                raise ValueError("Changed metric set")
            row["transition"] = {k: changes(prior[key][k], v) for k, v in current.items()}
        if source is not None:
            saved = source[split]
            if name in ("familiar", "omitted"):
                before = saved["native"]["cells"][name]
            else:
                before = saved["fields"][name]
            score = before["stages"][-1]
            old = torch.tensor(before["groups"])
            if (not ((old == 1) | (old == 0)).all() or int(old.sum()) != score["strict"]):
                raise ValueError("Wrong source measurements")
            row["source"] = dict(exact=score["exact"], strict=score["strict"],
                                 transition=changes(old.bool(), current["strict"]))
        out[key], flags[key] = row, current

    for split, (bank, strata, *_) in one.items():
        for prompt in (ASK, 29, 30):
            x, y = records(bank, prompt)
            prediction, loss = stopped(net, x, None, y, device)
            observe(split, str(prompt), prediction, y, loss, strata["familiar"])
        renamed_bank = renamed[split]
        alternative, _ = stopped(net, *renamed_bank[:3], device)
        other_right = (alternative == renamed_bank[2]).all(1)
        bank, strata, *_ = two[split]
        prediction, loss = stopped(net, *bank[:3], device)
        for name in ("familiar", "omitted"):
            observe(split, name, prediction, bank[2], loss, strata[name], other_right)
    if prior is not None and set(prior) != set(flags):
        raise ValueError("New panel")
    return out, flags
