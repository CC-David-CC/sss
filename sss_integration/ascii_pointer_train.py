"""Opt-in from-scratch SSS study of learned progress. Never opens a blind split."""

import argparse
from functools import partial
from pathlib import Path
import os, shutil, time, resource
from types import SimpleNamespace
import torch
from torch.nn import functional as F
from sss.records import file_sha256, digest
from sss.suites.ascii_school.attention import validation
from sss.suites.ascii_school.pointer_steps import (
    STEPS,
    BATCH,
    VERSION,
    examples,
    encoded,
)
from sss.suites.ascii_school.residual_report import read, require
from .ascii_recurrent import repeated, new_model
from .ascii_pointer_steps import forward, Progress
from .ascii_head_screen import PIN, atomic
from .ascii_school_cuda import (
    Host,
    make_opt,
    load_checkpoint,
    save_checkpoint,
    identity,
    materialize,
)
from .ascii_research import score, decode

ARMS = {
    "base": ("full", 1, False),
    "full3": ("full", 3, True),
    "inner3": ("inner", 3, True),
    "full2": ("full", 2, True),
    "full3plain": ("full", 3, False),
    "inner3plain": ("inner", 3, False),
}


def gate(a):
    require(
        time.time() + 180 < a.reserved_until
        and shutil.disk_usage(a.out).free > 13 * 2**30,
        "Allocation or storage reserve",
    )
    require(
        int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0])
        > 20 * 1024**2,
        "RAM reserve",
    )
    require(
        torch.cuda.mem_get_info()[0] + torch.cuda.memory_reserved() >= 6 * 2**30,
        "Device reserve",
    )
    for resource_name in ["io", "memory"]:
        require(
            float(
                Path("/proc/pressure", resource_name)
                .read_text()
                .split()[1]
                .split("=")[1]
            )
            < 8,
            "Resource pressure",
        )


def transition(old, current):
    if old is None:
        return None
    a, b = set(old), set(current)
    return dict(retained=len(a & b), lost=len(a - b), gained=len(b - a))


@torch.no_grad()
def assess(net, cases, scope, loops, adaptive):
    net.eval()
    device = next(net.parameters()).device
    rows = []
    if device.type == "cuda":
        torch.cuda.synchronize()
    t = time.monotonic()
    for i in range(0, len(cases), BATCH):
        batch = cases[i : i + BATCH]
        q = batch[0][1][1].index(1) - 1
        require(
            all(
                pair[1].index(1) == q + 1 and sum(pair[1]) == 2 for _, pair, _ in batch
            ),
            "Misaligned assessment",
        )
        x, y = materialize([pair for _, pair, _ in batch], device.type)
        if adaptive:
            out, used, capped = forward(net, x, scope, loops, q, "adaptive")
        else:
            out = forward(net, x, scope, loops, q)
            used = torch.full((len(x),), loops, device=device)
            capped = torch.zeros_like(used, dtype=torch.bool)
        require(bool(torch.isfinite(out).all()), "Nonfinite evaluation")
        pred = out.argmax(-1)
        exact = ((pred == y) | (y == -100)).all(1)
        correct = pred[:, q] == y[:, q]
        nll = F.cross_entropy(out.transpose(1, 2), y, reduction="none").sum(-1) / 2
        for (uid, _, hops), values in zip(
            batch,
            torch.stack([exact, correct, used, capped, nll], 1).tolist(),
            strict=True,
        ):
            success, first, passes, forced, loss = values
            rows.append(
                dict(
                    uid=uid,
                    hops=hops,
                    exact=int(success),
                    first=int(first),
                    passes=int(passes),
                    forced=int(forced),
                    loss=loss,
                )
            )
    seconds = time.monotonic() - t

    def stats(rs):
        passed = [r["uid"] for r in rs if r["exact"]]
        out = dict(
            total=len(rs),
            exact=len(passed),
            first=sum(r["first"] for r in rs),
            nll=sum(r["loss"] for r in rs) / len(rs),
            passes=sum(r["passes"] for r in rs),
            hist=[sum(r["passes"] == k for r in rs) for k in range(1, loops + 1)],
        )
        if adaptive:
            right = [r for r in rs if r["passes"] == r["hops"] and not r["forced"]]
            out.update(
                on_time=len(right),
                joint=sum(r["exact"] for r in right),
                early=sum(r["passes"] < r["hops"] and not r["forced"] for r in rs),
                late=sum(r["passes"] > r["hops"] and not r["forced"] for r in rs),
                timeout=sum(r["forced"] for r in rs),
            )
        return out

    return dict(
        **stats(rows),
        seconds=seconds,
        by_hop={
            str(k): stats([r for r in rows if r["hops"] == k]) for k in range(1, 4)
        },
        passed=sorted(r["uid"] for r in rows if r["exact"]),
    )


def review(net, scope, loops, learned, cases, previous):
    out = {"one": assess(net, cases, scope, 1, False)}
    if loops > 1:
        out["max"] = assess(net, cases, scope, loops, False)
    if learned:
        out["adaptive"] = assess(net, cases, scope, loops, True)
    for name, rec in out.items():
        rec["vs_one"] = transition(out["one"]["passed"], rec["passed"])
        rec["vs_prior"] = transition(
            previous[name]["passed"] if previous else None, rec["passed"]
        )
    return out


def restore(h, root, config):
    headpath = root / "head.json"
    if not headpath.exists():
        return []
    head = read(headpath)
    ix = head["round"]
    require(type(ix) is int and 1 <= ix <= 30, "Bad round")
    path = root / f"slot{ix % 2}.pt"
    require(file_sha256(path) == head["sha"], "Not the committed checkpoint")
    state = load_checkpoint(path)
    history = [read(root / f"trial-{i}" / "evaluation.json") for i in range(1, ix + 1)]
    meta = dict(config=config, round=ix, step=ix * STEPS, history=digest(history))
    require(
        meta == state["meta"] and digest(meta) == head["meta"], "Incompatible restart"
    )
    h.net.load_state_dict(state["net"])
    h.opt.load_state_dict(state["optimizer"])
    h.round, h.step = ix, ix * STEPS
    h.last = dict(candidate_sha256=identity(h.net))
    require(
        h.last["candidate_sha256"] == history[-1]["training"]["candidate_sha256"],
        "Changed candidate",
    )
    torch.set_rng_state(state["cpu"])
    torch.cuda.set_rng_state(state["gpu"])
    return history


def train(a, seed, arm, frozen):
    gate(a)
    scope, t, learned = ARMS[arm]
    root = a.out / f"{seed}-{arm}"
    root.mkdir(exist_ok=True, mode=0o700)
    h = Host.__new__(Host)
    h.net = new_model(seed).cuda()
    h.net.eval_dtype = torch.float32
    h.peak = 0.00055
    h.opt = make_opt(h.net, h.peak)
    h.schedule = lambda step, total, peak: peak * min(1.0, step / STEPS)
    h.step = h.round = 0
    h.total_steps = 30 * STEPS
    h.last = None
    h.args = SimpleNamespace(budget=2048)
    fixed = encoded("fixed", 0)
    q = fixed[0][1][1].index(1) - 1
    config = dict(
        study=VERSION,
        revision=a.revision,
        seed=seed,
        arm=arm,
        scope=scope,
        T=t,
        K=t,
        learned=learned,
        peak=h.peak,
        initial=identity(h.net),
        steps=STEPS,
        batch=BATCH,
        bank=PIN,
        fixed=digest([k for k, _, _ in fixed]),
        torch=str(torch.__version__),
        device=torch.cuda.get_device_name(),
    )
    history = restore(h, root, config)
    if not history and not (root / "config.json").exists():
        atomic(root / "config.json", config)
    require(read(root / "config.json") == config, "Changed configuration")
    ordinary = partial(repeated, h.net, loops=t, backward=t, scope=scope)
    for i in range(h.round + 1, a.until + 1):
        gate(a)
        start = time.monotonic()
        print("starting", seed, arm, i, flush=True)
        trial = root / f"trial-{i}"
        for old in (trial, root / "head.pending", root / f"slot{i % 2}.pending"):
            if old.exists():
                old.rename(root / f"interrupted-{old.name}-{time.time_ns()}")
        xs, labels = examples(i)
        request = dict(
            lesson_ids=[v["lesson_id"] for v in xs], batch_size=BATCH, steps=STEPS
        )
        progress = Progress(h.net, scope, t, labels, q) if learned else None
        h.net.forward = progress.run if progress else ordinary
        # Use the existing per-microbatch auxiliary objective hook.
        h.attention_loss = progress
        torch.cuda.reset_peak_memory_stats()
        h.train(request, xs, trial, h.last, None)
        h.net.forward = ordinary
        h.attention_loss = None
        tr = read(trial / "training.json")
        if progress:
            tr["progress_nll"] = float(torch.stack(progress.losses).sum()) / len(xs)
        torch.cuda.reset_peak_memory_stats()
        prior = history[-1] if history else {}
        fresh = encoded("new", i - 1)
        rec = dict(
            round=i,
            training=tr,
            labels=digest(labels),
            fresh_digest=digest([k for k, _, _ in fresh]),
            fixed=review(h.net, scope, t, learned, fixed, prior.get("fixed")),
            new=review(h.net, scope, t, learned, fresh, None),
        )
        passed, nll = score(h.net, [(k, v[1]) for k, v in frozen.items()], 3072)
        rec["school"] = dict(
            passed=passed,
            exact=len(passed),
            nll=nll,
            transition=transition(prior.get("school", {}).get("passed"), passed),
            skills={
                s: dict(
                    total=sum(v[0] == s for v in frozen.values()),
                    exact=sum(frozen[k][0] == s for k in passed),
                )
                for s in sorted({v[0] for v in frozen.values()})
            },
        )
        rec.update(
            tokens=prior.get("tokens", 0) + tr["tokens"],
            train_seconds=prior.get("train_seconds", 0) + tr["seconds"],
            decode_tps=decode(h.net),
            evaluation_peak=torch.cuda.max_memory_allocated(),
            rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        )
        rec["through_evaluation"] = time.monotonic() - start
        atomic(trial / "evaluation.json", rec)
        history.append(rec)
        meta = dict(config=config, round=i, step=h.step, history=digest(history))
        stem = f"slot{i % 2}"
        save_checkpoint(
            root,
            stem,
            dict(
                net=h.net.state_dict(),
                optimizer=h.opt.state_dict(),
                meta=meta,
                cpu=torch.get_rng_state(),
                gpu=torch.cuda.get_rng_state(),
            ),
            13 * 2**30,
        )
        sig = file_sha256(root / (stem + ".pt"))
        require(
            sig == (root / (stem + ".sha256")).read_text().split()[0],
            "Failed checkpoint verification",
        )
        atomic(root / "head.json", dict(round=i, sha=sig, meta=digest(meta)))
        print(
            "committed",
            seed,
            arm,
            i,
            [
                (key, v["exact"], v.get("on_time"), v.get("timeout"))
                for key, v in rec["new"].items()
            ],
            round(time.monotonic() - start, 2),
            flush=True,
        )
    del h.net.forward


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--arms", nargs="+", choices=ARMS, required=True)
    p.add_argument("--seeds", nargs="+", type=int, required=True)
    p.add_argument("--until", type=int, required=True, choices=range(1, 31))
    p.add_argument("--reserved-until", required=True, type=int)
    p.add_argument("--revision", required=True)
    a = p.parse_args()
    require(
        a.out.resolve().parent == Path("/dev/shm")
        and a.out.is_dir()
        and not a.out.is_symlink(),
        "Expected a private tmpfs allocation",
    )
    require(
        file_sha256(a.bank / "manifest.json") == PIN
        and os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8",
        "Wrong bank or backend",
    )
    torch.cuda.set_per_process_memory_fraction(0.62)
    torch.use_deterministic_algorithms(True)
    frozen = validation(a.bank)
    for j, seed in enumerate(a.seeds):
        for arm in a.arms[j:] + a.arms[:j]:
            train(a, seed, arm, frozen)
            torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
