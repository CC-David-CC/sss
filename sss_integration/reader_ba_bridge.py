"""Offline key substitution. Never called by training or the native evaluator."""

from contextlib import contextmanager

import torch

from sss.suites.ascii_school.structured_teaching import MASK, PAYLOAD, VALUES
from .dnpa_probe import identity
from .reader_compose_eval import infer


def require(condition, message):
    if not condition:
        raise ValueError(message)


def codes(tokens, second, first_trace=None):
    """Use the request and the frozen first trace only. No second row or answer labels."""
    n = len(tokens)
    require(n > 0 and n % VALUES == 0 and tokens.shape == (n, 99)
            and second.shape == (n,), "Incomplete table/program")
    k = tokens[:, 0]
    blocks = tokens.reshape(-1, VALUES, 99)
    ops = second.reshape(-1, VALUES)
    require(torch.equal(k, torch.arange(VALUES).repeat(n//VALUES))
            and (blocks[:, :, 1:] == blocks[:, :1, 1:]).all() and (ops == ops[:, :1]).all(),
            "Expected all keys in order on identical tables and instructions")
    rows = tokens[:, 2:98].reshape(n, 24, 4)
    match = (rows[:, :, :2] == tokens[:, None, :2]).all(-1)
    require((match.sum(-1) == 1).all(), "Ambiguous first row")
    payload = rows[:, :, 3]-PAYLOAD
    require(((payload >= 0) & (payload < VALUES)).all(), "Invalid payload")
    z = payload[match]
    require(torch.equal(z.reshape(-1, VALUES).sort(1).values.flatten(), k), "Unbalanced keys")
    if first_trace is None:
        return dict(correct=z, wrong=(z+1) % VALUES)
    require(first_trace.shape == (n,) and ((first_trace >= 0) & (first_trace < 24)).all(), "Invalid trace location")
    predicted = payload[torch.arange(n), first_trace]
    shifted = predicted.reshape(-1, VALUES).roll(1, 1).flatten()
    return dict(sham=k, correct=z, wrong=(z+1) % VALUES, predicted=predicted, shifted=shifted)


@torch.inference_mode()
def header_banks(net, device):
    """Generate separate dummy header states for free symbol and generated-stop calls."""
    require(not net.training and len(net.layers) == 8, "Expected a frozen eight-block reader")
    x = torch.full((32, 99), MASK, device=device)
    x[:, 0] = torch.arange(len(x), device=device) % VALUES
    dummy = torch.full_like(x[:, 0], MASK)
    out = {}
    for length, previous in ((99, None), (100, dummy)):
        head = net(x, dummy, previous)[1][3][:, 0]
        bank = head[:VALUES].clone()
        require(torch.isfinite(head).all() and torch.equal(bank[x[:, 0]], head)
                and len(torch.unique(bank, dim=0)) == VALUES, "Invalid dummy header")
        out[length] = bank
    return out


@contextmanager
def substitute(net, x, key, banks):
    """Verify isolation at each call before changing only the header of block five."""
    calls = []

    def replace(module, args):
        state, count, packet, patch = args
        width = state.size(1)
        bank = banks[width]
        require(count == 24 and packet == net.packet and patch is None
                and torch.equal(state[:, 0], bank[x[:, 0]]), "Header depends on suffix or batch")
        changed = state.clone()
        changed[:, 0] = bank[key]
        calls.append(width)
        return changed, count, packet, patch

    handle = net.layers[4].register_forward_pre_hook(replace)
    try:
        yield
        require(calls == [99, 100, 100, 100, 100], "Changed free decoding schedule")
    finally:
        handle.remove()


@torch.inference_mode()
def read(net, tokens, second, *, key=None, banks=None):
    """Return the usual stage outputs on CPU. Supply no hook for the native comparison."""
    require(not net.training and len(net.layers) == 8, "Expected a frozen eight-block reader")
    n = len(tokens)
    require(n > 0 and n % 32 == 0 and tokens.shape == (n, 99)
            and (second is None or second.shape == (n,)) and ((tokens[:, 0] >= 0) & (tokens[:, 0] < VALUES)).all(),
            "Expected complete batches of 32")
    require((key is None) == (banks is None), "Need both codes and banks")
    if key is not None:
        require(second is not None and key.shape == (n,) and key.dtype == torch.long and ((key >= 0) & (key < VALUES)).all(),
                "Invalid intervention key")
    device = next(net.parameters()).device
    before = identity(net)
    cpu = torch.get_rng_state()
    gpu = torch.cuda.get_rng_state(device) if device.type == "cuda" else None
    chunks = []
    for i in range(0, n, 32):
        x = tokens[i:i+32].to(device)
        op = None if second is None else second[i:i+32].to(device)
        if key is None:
            result = infer(net, x, op)
        else:
            with substitute(net, x, key[i:i+32].to(device), banks):
                result = infer(net, x, op)
        chunks.append({k: v.cpu() for k, v in result.items()})
    require(before == identity(net) and torch.equal(cpu, torch.get_rng_state())
            and (gpu is None or torch.equal(gpu, torch.cuda.get_rng_state(device))), "Frozen state changed")
    out = {k: torch.cat([r[k] for r in chunks]) for k in chunks[0]}
    require(all(torch.isfinite(x).all() for x in out.values()), "Nonfinite reading")
    return out


def compare_native(native, result, *, sham=False):
    """Require exact agreement through block four and check sham at every stage."""
    for name in ("outputs", "logits", "helper", "route", "state"):
        require(torch.equal(native[name][:, :2], result[name][:, :2]), "First read changed")
    if sham:
        require(torch.equal(native["outputs"], result["outputs"])
                and torch.equal(native["helper"], result["helper"])
                and torch.equal(native["route"].argmax(-1), result["route"].argmax(-1))
                and (native["logits"]-result["logits"]).abs().max() <= 1e-4, "Sham changed the reading")


def joint(result, loc, y, indices):
    """Partition originals by first/second native then first/second trace correctness."""
    rows = result["route"][indices, 1:3].argmax(-1)
    helpers = result["helper"][indices, 1:3]
    hit = (result["outputs"][indices, -1] == y[indices]).all(1)
    flags = torch.cat((rows == loc[indices], helpers == loc[indices]), 1)
    labels = flags.long() @ torch.tensor([8, 4, 2, 1])
    counts = torch.bincount(labels, minlength=16)
    exact = torch.bincount(labels[hit], minlength=16)
    return {f"{i:04b}": dict(n=int(counts[i]), exact=int(exact[i])) for i in range(16)}


def paired(before, after, target):
    """Count complete free outputs, including the generated stop, against the unchanged key."""
    require(before.shape == after.shape == target.shape and target.ndim == 2 and target.size(1) == 2,
            "Unpaired outputs")
    a = (before == target).all(1)
    b = (after == target).all(1)
    return dict(n=len(a), both=int((a & b).sum()), rescued=int((~a & b).sum()), lost=int((a & ~b).sum()),
                flips=int((before != after).any(1).sum()))


def contrast(before, after, y, indices, names):
    """Pair two interventions per view and at the level of whole tables."""
    left, right = before["outputs"][:, -1], after["outputs"][:, -1]
    views = {name: paired(left[idx], right[idx], y[idx]) for name, idx in zip(names, indices.T, strict=True)}
    a, b = [(p[indices] == y[indices]).all(-1).all(-1) for p in (left, right)]
    changed = (left[indices] != right[indices]).any(-1).any(-1)
    return dict(views=views, groups=dict(n=len(a), both=int((a & b).sum()), rescued=int((~a & b).sum()),
                                        lost=int((a & ~b).sum()), flips=int(changed.sum())))


def resample(before, after, indices, y):
    """Resample intact validation tables only for the 576 omitted originals."""
    from random import Random

    require(indices.shape == (48*VALUES, 6), "Expected all 48 validation tables")
    a, b = [(r["outputs"][indices, -1] == y[indices]).all(-1).all(-1) for r in (before, after)]
    changes = (b.int()-a.int()).reshape(48, VALUES).sum(1).tolist()
    rng = Random(7615)
    draws = sorted(sum(changes[rng.randrange(48)] for _ in range(48)) for _ in range(2000))
    return dict(delta=sum(changes), lower=draws[49], upper=draws[1949])


def diagnostics(result, tokens, second, loc, target, idx, keys):
    """Use labels only in scoring. Payload recoding is an external locator check."""
    rows = tokens[:, 2:98].reshape(-1, 24, 4)
    original = idx[:, 0]
    chosen = result["route"][:, 1].argmax(-1)
    native_key = rows[torch.arange(len(rows)), chosen, 3]-PAYLOAD
    key = keys["correct"]
    wrong = keys["wrong"]
    start = keys["sham"]
    both_changed = (key != start) & (wrong != start)
    fixed = key+PAYLOAD == target[:, 0]
    answer = result["outputs"][:, -1]
    select = (rows[:, :, 0] == wrong[:, None]) & (rows[:, :, 1] == second[:, None])
    require((select.sum(1) == 1).all(), "Ambiguous wrong endpoint")
    alt = target.clone()
    alt[:, 0] = rows[:, :, 3][select]
    require((alt[:, 0] != target[:, 0]).all(), "Wrong key preserves answer")
    generated = (answer == target).all(1)
    follows = (answer == alt).all(1)
    subsets = {}
    for name, mask in (("all", torch.ones_like(fixed)), ("correct_equals_start", key == start),
                       ("wrong_equals_start", wrong == start), ("both_change", both_changed),
                       ("fixed", fixed), ("not_fixed", ~fixed)):
        chosen = original[mask[original]]
        subsets[name] = dict(n=len(chosen), exact=int(generated[chosen].sum()), wrong_oracle=int(follows[chosen].sum()))
    locations = {name: int((pred[original] == key[original]).sum())
                 for name, pred in (("native", native_key), ("trace", keys["predicted"]), ("shifted", keys["shifted"]))}
    return dict(subsets=subsets, payload_match=locations, joint=joint(result, loc, target, original))


@torch.inference_mode()
def panel(net, prepared, expected, *, validation=False):
    """Require a replay of the unmodified panel before constructing any interventions."""
    from itertools import combinations
    from time import perf_counter

    from .reader_compose_eval import dependency, evaluate, ordering, stages

    device = next(net.parameters()).device
    require(not net.training, "Expected an evaluation model")
    start = perf_counter()
    before = identity(net)
    actual = evaluate(net, {"panel": prepared}, device, trace_dependency=True)["panel"]
    require(actual == expected and identity(net) == before, "Native replay mismatch")
    elapsed = {"replay": perf_counter()-start}
    bank, strata, forward, _, tables = prepared
    x, op, y, loc, _ = bank
    require(not validation or tables == 48, "Incomplete validation")
    start = perf_counter()
    native = read(net, x, op)
    elapsed["native"] = perf_counter()-start
    start = perf_counter()
    banks = header_banks(net, device)
    keys = codes(x, op, native["helper"][:, 1])
    elapsed["header"] = perf_counter()-start
    results = {"native": native}
    for name, key in keys.items():
        start = perf_counter()
        observed = read(net, x, op, key=key, banks=banks)
        compare_native(native, observed, sham=name == "sham")
        elapsed[name] = perf_counter()-start
        results[name] = observed
    require(identity(net) == before, "Reader changed")
    start = perf_counter()
    reports = {}
    for name, observed in results.items():
        cells = {}
        for group, (names, idx) in strata.items():
            rows, flags = stages(observed, y, loc, names, idx, False)
            if name == "native":
                ref = expected["cells"][group]
                require(rows == ref["stages"] and flags == ref["groups"]
                        and dependency(observed, y, loc, idx[:, 0]) == ref["dependency"], "Native drift")
            cells[group] = dict(stages=rows, **diagnostics(observed, x, op, loc, y, idx, keys))
        reports[name] = dict(cells=cells, order=ordering(y[forward], observed["outputs"][forward, -1]))
    pairs = {}
    for a, b in combinations(results, 2):
        pairs[f"{a}_to_{b}"] = {group: contrast(results[a], results[b], y, idx, names)
                               for group, (names, idx) in strata.items()}
    intervals = {}
    if validation:
        for control in ("sham", "wrong"):
            intervals[control] = resample(results[control], results["correct"], strata["omitted"][1], y)
    elapsed["scoring"] = perf_counter()-start
    return dict(model=before, n=tables, arms=reports, pairs=pairs, correct_minus=intervals, seconds=elapsed)
