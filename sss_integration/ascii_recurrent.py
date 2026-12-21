"""Isolated CPU depth diagnostic. No launcher, parent or evaluation data."""

import argparse
import math
import os
import resource
import time
from collections import Counter
from pathlib import Path

import torch
import torch.nn.functional as F

from sss.records import canonical, digest
from sss.suites.ascii_school.school import School

from .ascii_residual import fingerprint
from .ascii_residual_fixture import panels
from .ascii_school_cuda import PROFILES, Small, identity, make_opt, materialize


def segments(net, scope):
    stack = tuple(net.layers)
    if scope == "full":
        return (), stack, ()
    if scope != "inner" or len(stack) != 8:
        raise ValueError("Inner recurrence requires an eight-block model")
    return stack[:2], stack[2:6], stack[6:]


def repeated(net, tokens, loops, backward, trace=None, *, scope="full"):
    """Revisit the original input on each pass. Keep only the final K graphs."""
    if (
        type(loops) is not int
        or type(backward) is not int
        or not 1 <= backward <= loops
    ):
        raise ValueError("Expected integer 1 <= K <= T")
    angle = torch.arange(tokens.shape[1], device=tokens.device)[:, None] * net.omega
    dtype = net.training_dtype if net.training else getattr(net, "eval_dtype", torch.bfloat16)
    c, s = angle.cos().to(dtype), angle.sin().to(dtype)
    prefix, core, suffix = segments(net, scope)
    x = net.embed(tokens).to(dtype)
    # The fixed input to the repeated part is produced once. Reinject it on
    # each traversal, including the first retained traversal after truncation.
    for layer in prefix:
        x = layer(x, c, s)
    h = None
    track = torch.is_grad_enabled()
    for i in range(loops):
        keep = track and i >= loops - backward
        with torch.set_grad_enabled(keep):
            prev = h
            h = x if h is None else h + x
            for layer in core:
                h = layer(h, c, s)
        if trace is not None:
            with torch.no_grad():
                trace.append(
                    {
                        "graph": keep,
                        "norm": float(h.norm()),
                        "delta": None if prev is None else float((h - prev).norm()),
                    }
                )
    for layer in suffix:
        h = layer(h, c, s)
    return F.linear(net.final(h.float()), net.embed.weight)


def paired(net, reference):
    def stats(parts):
        dot = g2 = r2 = diff = 0.0
        flips = count = 0
        for g, r in parts:
            dot += (g * r).sum(dtype=torch.double).item()
            g2 += g.square().sum(dtype=torch.double).item()
            r2 += r.square().sum(dtype=torch.double).item()
            diff += (g - r).square().sum(dtype=torch.double).item()
            flips += int(((g * r) < 0).sum())
            count += int(((g != 0) & (r != 0)).sum())
        return {
            "cosine": dot / math.sqrt(g2 * r2) if g2 * r2 else None,
            "relative_l2": math.sqrt(diff / r2) if r2 else None,
            "norm_ratio": math.sqrt(g2 / r2) if r2 else None,
            "opposite": flips,
            "both_nonzero": count,
        }

    groups = {"all": []}
    for name, p in net.named_parameters():
        group = name.split(".")[1] if name.startswith("layers.") else name.split(".")[0]
        pair = (p.grad, reference[name])
        groups["all"].append(pair)
        groups.setdefault(group, []).append(pair)
    return {name: stats(v) for name, v in groups.items()}


def practice():
    selector, lessons, pools, _ = panels()
    selector.assert_frozen()
    ids = selector._select(pools, sorted(pools), Counter(), [])
    return [School.example(lessons[k], k) for k in ids]


def inputs(examples):
    return materialize(
        [(e["tokens"] + e["targets"][-1:], b"\0" + e["mask"]) for e in examples], "cpu"
    )


def new_model(seed):
    torch.manual_seed(seed)
    net = Small(*PROFILES["small"])
    net.training_dtype = torch.float32
    if sum(p.numel() for p in net.parameters()) != 30482944:
        raise ValueError("Unexpected model size")
    return net


def budget():
    # Refuse additional CPU work if the machine is under pressure.
    if torch.version.cuda is not None or len(os.sched_getaffinity(0)) != 1:
        raise RuntimeError("Use a single pinned CPU and a CPU-only build")
    if os.getloadavg()[0] > (os.cpu_count() or 1) * 0.80:
        raise RuntimeError("CPU headroom too low")
    if (
        int(
            next(
                x
                for x in Path("/proc/meminfo").read_text().splitlines()
                if x.startswith("MemAvailable:")
            ).split()[1]
        )
        < 6 * 1024**2
    ):
        raise RuntimeError("Insufficient host memory")


def measure(net, x, y, t, k, ref):
    opt = make_opt(net, 0.00055)
    buffers = {p.untyped_storage().data_ptr() for p in net.parameters()}
    saved = {}

    def pack(z):
        mem = z.untyped_storage()
        if mem.data_ptr() not in buffers:
            saved[mem.data_ptr()] = mem.nbytes()
        return z.detach()

    calls = Counter()

    def track(layer, args, out):
        calls[torch.is_grad_enabled()] += 1

    handles = [m.register_forward_hook(track) for m in net.layers]
    trace = []
    start = time.monotonic()
    try:
        with torch.autograd.graph.saved_tensors_hooks(pack, lambda z: z):
            scores = repeated(net, x, t, k, trace)
            loss = F.cross_entropy(scores.flatten(0, 1), y.flatten())
    finally:
        for h in handles:
            h.remove()
    if calls[True] != 8 * k or sum(calls.values()) != 8 * t:
        raise ValueError("Block counts changed")
    forward_s = time.monotonic() - start
    start = time.monotonic()
    loss.backward()
    backward_s = time.monotonic() - start
    logit_hash = fingerprint(scores)
    if ref is None:
        ref = (
            logit_hash,
            {name: p.grad.detach().clone() for name, p in net.named_parameters()},
        )
    if logit_hash != ref[0]:
        raise ValueError("K altered the forward computation")
    agreement = paired(net, ref[1])
    norm = float(
        torch.nn.utils.clip_grad_norm_(
            net.parameters(), 1.0, error_if_nonfinite=True, foreach=True
        )
    )
    opt.step()
    with torch.no_grad():
        after = F.cross_entropy(
            repeated(net, x, t, k).flatten(0, 1), y.flatten()
        ).item()
    return ref, {
        "t": t,
        "k": k,
        "blocks": sum(calls.values()),
        "differentiated": calls[True],
        "objective": float(loss.detach()),
        "after": after,
        "gradient_norm": norm,
        "agreement": agreement,
        "forward_s": forward_s,
        "backward_s": backward_s,
        "logits": logit_hash,
        "states": trace,
        "saved_nonparameter_storage": sum(saved.values()),
    }


def screen(out):
    budget()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    out.mkdir(mode=0o700)
    batch = practice()[:2]
    x, y = inputs(batch)
    rows = []
    parent = None
    for t, windows in ((1, [1]), (2, [2, 1]), (8, [8, 4, 2, 1]), (64, [1])):
        ref = None
        for k in windows:
            budget()
            net = new_model(4201)
            current = identity(net)
            if parent is not None and current != parent:
                raise ValueError("Mismatched scratch initialization")
            parent = current
            ref, row = measure(net, x, y, t, k, ref)
            if t == 64:
                row["agreement"] = None
            rows.append(row)
            print(
                t,
                k,
                row["objective"],
                row["after"],
                row["saved_nonparameter_storage"],
                flush=True,
            )
            del net
    result = {
        "study": "depth-cpu-v1",
        "seed": 4201,
        "parent": parent,
        "torch": str(torch.__version__),
        "batch": digest([[e["lesson_id"], e["mask"].hex()] for e in batch]),
        "tokens": sum(len(e["tokens"]) for e in batch),
        "labels": int((y != -100).sum()),
        "rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "rows": rows,
    }
    tmp = out / "provisional.json"
    tmp.write_bytes(canonical(result))
    tmp.rename(out / "depth.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    screen(parser.parse_args().destination)
