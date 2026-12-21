"""Paired read-only inference replay on the sealed 30M parents. No optimizer."""

import argparse
import json
import os
import shutil
import tempfile
import time
from functools import partial
from pathlib import Path
from statistics import median

import torch
from sss.records import digest
from sss.suites.ascii_school.displacement import LATE
from sss.suites.ascii_school.residual_report import require, read
from .ascii_head_screen import PIN, PARENTS, corpus, parent
from .ascii_recurrent import repeated, new_model
from .ascii_research import decode, score
from .ascii_school_cuda import identity

CONDITIONS = (
    "full1",
    "inner1",
    "full2",
    "inner2",
    "inner3",
    "full3",
    "inner5",
    "full4",
    "inner4",
    "inner7",
)
CONTRASTS = (
    ("inner2", "full2"),
    ("inner3", "full2"),
    ("inner3", "full3"),
    ("inner5", "full3"),
    ("inner4", "full4"),
    ("inner7", "full4"),
)


def check(args):
    require(time.time() + 30 < args.reserved_until, "Lease end")
    require(
        shutil.disk_usage(args.output.parent).free > 4 * 2**30, "Small report reserve"
    )
    mem = Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]
    require(int(mem) > 20 * 1024**2, "Memory pressure")
    require(
        torch.cuda.mem_get_info()[0] + torch.cuda.memory_reserved() > 6 * 2**30,
        "Device pressure",
    )
    for name in ("io", "memory"):
        require(
            float(Path("/proc/pressure", name).read_text().split()[1].split("=")[1])
            < 8,
            "Host pressure",
        )


def transitions(now, ref):
    return dict(
        exact=len(now),
        retained=len(now & ref),
        gained=len(now - ref),
        lost=len(ref - now),
    )


def bind(net, name):
    require(name in CONDITIONS, "Unknown loop variant")
    t = int(name[-1])
    net.forward = partial(repeated, net, loops=t, backward=t, scope=name[:-1])


def invocation_order(net, name):
    t = int(name[-1])
    seen = []
    hooks = [
        m.register_forward_hook(lambda mod, inp, out, i=i: seen.append(i + 1))
        for i, m in enumerate(net.layers)
    ]
    try:
        net(torch.tensor([[1, 4, 35, 2, 5]], device=net.embed.weight.device))
    finally:
        for h in hooks:
            h.remove()
    expected = (
        list(range(1, 9)) * t
        if name.startswith("full")
        else [1, 2] + [3, 4, 5, 6] * t + [7, 8]
    )
    require(seen == expected, "Incorrect block order")
    return seen


@torch.no_grad()
def compare(args, seed, bank, old):
    _, groups, _, frozen, panels = bank
    fresh = panels[0]
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        weights = parent(args.parents, seed, Path(td))["weights"]
        net = new_model(seed)
        net.load_state_dict(weights)
        del weights
    net.cuda().eval().requires_grad_(False)
    net.eval_dtype = torch.float32
    candidate = identity(net)
    require(
        candidate == next(r["candidate"] for r in read(PARENTS) if r["seed"] == seed),
        "Wrong weights",
    )
    require(sum(p.numel() for p in net.parameters()) == 30482944, "Wrong model")
    suites = {
        "frozen": [(k, v[1]) for k, v in frozen.items()],
        "fresh": [(k, v[1]) for k, v in fresh.items()],
        "lookup": [
            (i, item) for i, item in enumerate(item for g in groups for item in g)
        ],
    }
    by_skill = {
        s: {k for k, v in frozen.items() if v[0] == s}
        for s in sorted({v[0] for v in frozen.values()})
    }
    require(
        [len(v) for v in suites.values()] == [675, 168, 288] and len(by_skill) == 21,
        "Coverage",
    )
    variants = {}
    right = {}
    shift = (seed - 4201) * 3
    order = CONDITIONS[shift:] + CONDITIONS[:shift]
    for name in order:
        check(args)
        bind(net, name)
        seq = invocation_order(net, name)
        torch.cuda.reset_peak_memory_stats()
        tic = time.monotonic()
        counts = {}
        losses = {}
        for k, items in suites.items():
            passed, losses[k] = score(net, items, 4096)
            counts[k] = set(passed)
        torch.cuda.synchronize()
        right[name] = counts
        variants[name] = dict(
            sequence=seq,
            nll=losses,
            eval_seconds=time.monotonic() - tic,
            peak_allocated=torch.cuda.max_memory_allocated(),
            timings=[],
        )
        print(seed, name, len(seq), *[len(v) for v in counts.values()], flush=True)
    require(
        right["inner1"] == right["full1"]
        and variants["inner1"]["nll"] == variants["full1"]["nll"],
        "One-pass mismatch",
    )
    for name, arm in (("full1", "A"), ("full2", "H")):
        v = next(
            r["observations"][0]
            for r in old["runs"]
            if r["config"]["seed"] == seed and r["config"]["arm"] == arm
        )
        require(
            [len(v) for v in right[name].values()]
            == [v["exact"], v["fresh"], v["diagnostic"]["exact"]],
            "Prior replay mismatch",
        )
    for i in range(4):
        for name in order if i % 2 == 0 else reversed(order):
            check(args)
            bind(net, name)
            variants[name]["timings"].append(decode(net))
    paired = {}
    for name, v in variants.items():
        v["tps"] = median(v["timings"])
        v["answers"] = {
            s: transitions(now, right["full1"][s]) for s, now in right[name].items()
        }
        v["skills"] = {
            s: dict(
                total=len(ids),
                **transitions(
                    ids & right[name]["frozen"], ids & right["full1"]["frozen"]
                ),
            )
            for s, ids in by_skill.items()
        }
    for a, b in CONTRASTS:
        paired[a + "-" + b] = {
            s: transitions(now, right[b][s]) for s, now in right[a].items()
        }
    require(
        identity(net) == candidate and all(p.grad is None for p in net.parameters()),
        "Weights changed",
    )
    return dict(
        seed=seed,
        checkpoint=LATE[seed],
        candidate=candidate,
        variants=variants,
        contrasts=paired,
        order=list(order),
    )


def main():
    p = argparse.ArgumentParser()
    for key in ("bank", "parents", "output"):
        p.add_argument(key, type=Path)
    p.add_argument("--reserved-until", type=int, required=True)
    p.add_argument("--revision", required=True)
    args = p.parse_args()
    require(
        len(args.revision) == 40
        and all(c in "0123456789abcdef" for c in args.revision),
        "Revision",
    )
    require(
        not args.output.exists()
        and not args.output.is_symlink()
        and not any(
            args.output.resolve().is_relative_to(x.resolve())
            for x in [args.bank, args.parents]
        ),
        "New independent destination required",
    )
    require(
        os.environ.get("CUDA_VISIBLE_DEVICES") and torch.cuda.device_count() == 1,
        "One assigned device only",
    )
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.52)
    torch.use_deterministic_algorithms(True)
    torch.set_float32_matmul_precision("highest")
    check(args)
    bank = corpus(args.bank)
    old = read(PARENTS.parents[1] / "fixture-v1/attention.json")
    report = dict(
        study="loop-scope-512-v1",
        revision=args.revision,
        bank=PIN,
        panel=bank[2],
        fresh=digest(list(bank[-1][0])),
        torch=str(torch.__version__),
        gpu=torch.cuda.get_device_name(),
        runs=[],
    )
    for seed in LATE:
        check(args)
        report["runs"].append(compare(args, seed, bank, old))
        torch.cuda.empty_cache()
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        ready = Path(tmp) / "report"
        ready.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        os.link(ready, args.output)


if __name__ == "__main__":
    main()
