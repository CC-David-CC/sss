"""Offline packet assay. Change only the answer prompt's row weights in block four."""

import torch

from sss.suites.ascii_school.reader_compose import Request, functions
from sss.suites.ascii_school.structured_teaching import VALUES
from .dnpa_probe import identity
from .reader_ba_bridge import require
from .reader_compose import encode
from .reader_compose_eval import infer
from .structured_teaching import Bank


def preferences(recipient, donor, rows, control="aligned"):
    """One probability vector per request and head. Preserve the recipient outside rows."""
    require(recipient.ndim == 3 and recipient.shape == donor.shape and recipient.numel()
            and recipient.device == donor.device and recipient.dtype == donor.dtype
            and recipient.dtype in (torch.float32, torch.float64), "Expected matched floating weights")
    n, h, width = recipient.shape
    require(rows.dtype == torch.bool and rows.device == recipient.device
            and rows.shape == (width,) and rows.any(), "Expected a nonempty row mask")
    for weights in (recipient, donor):
        require(torch.isfinite(weights).all() and (weights >= 0).all()
                and (weights.sum(-1)-1).abs().max() <= 8*torch.finfo(weights.dtype).eps,
                "Invalid probability vector")
    target, source = recipient[..., rows], donor[..., rows]
    if control == "heads":
        require(h > 1, "Need another head")
        source = source.roll(1, 1)
    elif control == "rows":
        count = source.size(2)
        require(count > h, "Need more rows than heads")
        a, b = torch.arange(count, device=rows.device), torch.arange(h, device=rows.device)
        index = (a[None, :] - b[:, None] - 1) % count
        source = source.gather(2, index.expand(n, -1, -1))
    else:
        require(control == "aligned", "Unknown weight control")
    # Never divide by zero. When either mass is zero keep the entire receiving head.
    dest = target.double().sum(-1, keepdim=True)
    src = source.double().sum(-1, keepdim=True)
    skip = (dest == 0) | (src == 0)
    ratio = source.double()/src.masked_fill(skip, 1)
    original = skip | (target == source).all(-1, keepdim=True)
    out = recipient.clone()
    out[..., rows] = torch.where(original, target, (ratio*dest).to(target.dtype))
    error = (out[..., rows].double().sum(-1, keepdim=True)-dest).abs()
    require((error <= 8*torch.finfo(out.dtype).eps*dest).all(), "Row mass drift")
    return out, dict(zero_recipient=int((dest == 0).sum()), zero_donor=int((src == 0).sum()),
                     unchanged_zero=int(skip.sum()), max_error=float(error.max()))


def _decode(net, x, op, source=None, control="aligned"):
    """Capture or replace one pre-projection read on every normal forward."""
    block = net.layers[3]
    saved, applied, pending, audit = [], [], [], []
    calls = (99, 100, 100, 100, 100)
    require(source is None or len(source) == len(calls), "Missing donor forward")

    def record(_, args, packed):
        b, t, width = packed.shape
        require(not pending and len(saved) < len(calls) and t == calls[len(saved)] and b == len(x), "Out of order")
        h = block.heads
        q, k, v = packed.view(b, t, 3, h, width//(3*h)).permute(2, 0, 3, 1, 4)
        bank = Bank(k[:, :, 3:98:4], v[:, :, 5:98:4])
        native, weights = bank.read(q[:, :, 98:])
        own = weights[:, :, 0]
        index = len(saved)
        saved.append(own.clone())
        donor = own if source is None else source[index]
        mask = torch.ones(24, device=x.device, dtype=torch.bool)
        chosen, report = preferences(own, donor, mask, control)
        applied.append(chosen)
        audit.append(report)
        # Keep the same matrix dimensions, including on the four stop forwards.
        altered = weights.clone()
        altered[:, :, 0] = chosen
        pending.append((native, altered @ bank.values))

    def insert(_, args):
        full, = args
        expected, changed = pending.pop()
        def view(a):
            return a.transpose(1, 2).reshape(len(x), -1, full.size(-1))

        require(torch.equal(full[:, 98:], view(expected)), "Native prompt reconstruction failed")
        result = full.clone()
        result[:, 98] = view(changed)[:, 0]
        return (result,)

    capture = block.qkv.register_forward_hook(record)
    try:
        hook = block.out.register_forward_pre_hook(insert)
        try:
            result = infer(net, x, op)
        finally:
            hook.remove()
    finally:
        capture.remove()
    require(not pending and len(saved) == len(calls) and all(torch.isfinite(v).all() for v in result.values()),
            "Incomplete free decoding")
    require(torch.equal(saved[0].mean(1), result["route"][:, 1]), "Route mismatch")
    return result, saved, applied, audit


def _rank(weights, row):
    target = weights.gather(1, row[:, None])
    better = (weights > target).sum(1)
    ties = (weights == target).sum(1)
    return dict(rank=better+1, tied=ties > 1, unique=(better == 0) & (ties == 1),
                mass=target[:, 0], selected=weights.argmax(1))


def _outcome(result, weights, loc, y, other, reports):
    symbol, stop = (result["outputs"][:, -1] == y).unbind(1)
    return dict(first=_rank(weights.mean(1), loc[:, 0]),
                second=_rank(result["route"][:, 2], loc[:, 1]),
                symbol=symbol, stop=stop, exact=symbol & stop,
                follows_other=(result["outputs"][:, -1] == other).all(-1), reports=reports)


@torch.inference_mode()
def compare(net, requests):
    """Private per-request observations for one command pair. No optimizer or loading."""
    require(net.packet and len(net.layers) == 8 and not any(m.training for m in net.modules())
            and all(p.dtype == torch.float32 and p.device.type == "cpu" for p in net.parameters()),
            "Expected an evaluation-mode FP32 CPU packet reader")
    require(requests and all(len(r.ops) == 2 and r.ops == requests[0].ops for r in requests),
            "Group by command pair")
    for table in {r.table for r in requests}:
        functions(table)
    initial, rng = identity(net), torch.get_rng_state()
    sibling = (requests[0].ops[0], 1-requests[0].ops[1])

    def partners(offset):
        changed = [Request(r.table, (r.key+offset) % VALUES, sibling) for r in requests]
        return encode(changed, "cpu")[:4]

    x, op, y, loc, _ = encode(requests, "cpu")
    same, flip, other, correct = partners(0)
    wrong, alternate, _, shifted = partners(1)
    require(torch.equal(same, x) and torch.equal(wrong[:, 1:], x[:, 1:])
            and torch.equal(flip, alternate) and (op != flip).all()
            and (y[:, 0] != other[:, 0]).all() and torch.equal(loc[:, 0], correct[:, 0])
            and (loc[:, 0] != shifted[:, 0]).all(), "Donor misalignment")
    baseline = infer(net, x, op)
    _, own, _, _ = _decode(net, x, op)
    _, peer, _, _ = _decode(net, same, flip)
    _, adjacent, _, _ = _decode(net, wrong, alternate)

    def forced(rows):
        return [torch.zeros_like(w).scatter_(2, rows[:, None, None].expand(-1, w.size(1), 1), 1)
                for w in own]

    result = {"native": _outcome(baseline, own[0], loc, y, other, [])}
    for name, weights in (("self", own), ("sibling", peer), ("wrong_key", adjacent),
                          ("heads", peer), ("rows", peer), ("first", forced(loc[:, 0])),
                          ("wrong_first", forced(shifted[:, 0]))):
        mode = name if name in ("heads", "rows") else "aligned"
        reading, original, used, reports = _decode(net, x, op, weights, mode)
        require(all(torch.equal(a, b) for a, b in zip(own, original, strict=True)),
                "Recipient preferences changed before intervention")
        if name == "self":
            require(all(torch.equal(reading[k], v) for k, v in baseline.items())
                    and all(torch.equal(a, b) for a, b in zip(own, used, strict=True)),
                    "Self replacement changed behavior")
        result[name] = _outcome(reading, used[0], loc, y, other, reports)
    require(initial == identity(net) and torch.equal(rng, torch.get_rng_state()), "Frozen state changed")
    return result


def effects(native, changed):
    """Cross the change in unique first choice with final stopped correctness."""
    n = native["exact"].numel()
    for result in (native, changed):
        for flag in (result["exact"], result["symbol"], result["stop"], result["follows_other"],
                     result["first"]["unique"], result["second"]["unique"]):
            require(n and flag.shape == (n,) and flag.dtype == torch.bool, "Unpaired flags")
        require(result["first"]["rank"].shape == (n,)
                and torch.equal(result["exact"], result["symbol"] & result["stop"])
                and not (result["exact"] & result["follows_other"]).any(), "Inconsistent outcome")

    def paired(before, after):
        return dict(retained=before & after, lost=before & ~after, gained=~before & after,
                    neither=~before & ~after)

    first = paired(native["first"]["unique"], changed["first"]["unique"])
    second = paired(native["second"]["unique"], changed["second"]["unique"])
    exact = paired(native["exact"], changed["exact"])
    def cross(changes):
        return {a: {b: int((left & right).sum()) for b, right in exact.items()}
                for a, left in changes.items()}

    return dict(n=n, first_by_exact=cross(first),
                gained_both=int((first["gained"] & second["gained"] & exact["gained"]).sum()),
                second_by_exact=cross(second),
                rank_improved=int((changed["first"]["rank"] < native["first"]["rank"]).sum()),
                final_symbol=int(changed["symbol"].sum()), final_stop=int(changed["stop"].sum()),
                final_other=int(changed["follows_other"].sum()))
