"""Isolated 30M attention continuation. Uses Host.train and the locked SSS banks."""

import argparse
import gzip
import json
import os
import resource
import shutil
import tempfile
import time
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import torch

from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school import equal_practice, path_practice
from . import ascii_path_aux, ascii_path_row
from sss.suites.ascii_school.attention import (
    ARMS,
    BATCH,
    CONTRAST_ARMS,
    HORIZON,
    LAYER,
    MATRIX,
    RATE,
    ROW_ARMS,
    STEPS,
    WEIGHT,
    depth,
    lessons,
    probes,
    validation,
    verify_splits,
)
from sss.suites.ascii_school.call_practice import POLICIES, mix
from sss.suites.ascii_school.displacement import LATE
from sss.suites.ascii_school.residual_report import read, require
from tools.residual.dense_history import verify_inputs

from .ascii_call_screen import decisions
from .ascii_heads import Supervision, aligned, mute, observe, statistics
from .ascii_recurrent import new_model, repeated
from .ascii_research import decode, probe, score
from .ascii_same_table import oracle
from .ascii_school_cuda import (
    Host,
    identity,
    load_checkpoint,
    make_opt,
    materialize,
    save_checkpoint,
)

PIN = "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7"
PARENTS = Path(__file__).parents[1] / "docs/residual/dense512/sources.json"


PATH_ARMS = path_practice.ARMS + ascii_path_row.ALL


def ram_only(mounts):
    """Require a read-only root and reject writable aliases of its device."""
    entries = [line.split() for line in mounts.splitlines()]
    root = [r for r in entries if r[4] == "/"]
    if len(root) != 1:
        return False
    disk = root[0][2]
    return all("ro" in r[5].split(",") for r in entries if r[2] == disk) and any(
        r[4] == "/tmp" and r[r.index("-") + 1] == "tmpfs" for r in entries
    )


def reserve(args):
    if not args.ram_trials:
        return 44 * 2**30
    shm = Path("/dev/shm")
    dest = args.out.resolve()
    require(
        dest.parent == shm
        and dest.stat().st_dev == shm.stat().st_dev
        and dest.stat().st_uid == os.getuid()
        and dest.stat().st_mode & 0o077 == 0
        and set(args.arms) <= set(equal_practice.ARMS) | set(PATH_ARMS)
        and any(
            line.split()[4] == str(shm) and " - tmpfs " in line
            for line in Path("/proc/self/mountinfo").read_text().splitlines()
        ),
        "Private tmpfs study output required",
    )
    if not ram_only(Path("/proc/self/mountinfo").read_text()):
        require(shutil.disk_usage("/").free > 44 * 2**30, "Disk pressure")
    return 17 * 2**30


def check(args):
    require(time.time() + 90 < args.reserved_until, "Near allocation boundary")
    require(shutil.disk_usage(args.out).free > reserve(args), "Output reserve")
    require(
        int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0])
        > 20 * 1024**2,
        "Host pressure",
    )
    require(
        torch.cuda.mem_get_info()[0] + torch.cuda.memory_reserved() >= 6 * 2**30,
        "GPU reserve",
    )
    for name in ("io", "memory"):
        require(
            float(Path("/proc/pressure", name).read_text().split()[1].split("=")[1])
            < 8,
            "Resource pressure",
        )


def corpus(bank):
    require(file_sha256(bank / "manifest.json") == PIN, "Wrong bank")
    manifest = read(bank / "manifest.json")
    frozen = validation(bank)
    practice = bank / "practice.jsonl.gz"
    require(
        file_sha256(practice) == manifest["sha256"]["practice"], "Practice bank changed"
    )
    with gzip.open(practice, "rb") as stream:
        exclude = set(frozen) | {json.loads(line)["id"] for line in stream}
    planned = [lessons(i) for i in range(1, HORIZON + 1)]
    groups = probes()
    verify_splits(planned, groups, frozen)
    key = digest([oracle(g) for g in groups])
    stub = SimpleNamespace(school=SimpleNamespace(manifest=manifest))
    panels = [
        {k: (s, p) for k, p, s in probe(stub, f"head-v1/{i}", exclude)}
        for i in range(HORIZON + 1)
    ]
    return planned, groups, key, frozen, panels


def parent(root, seed, temp):
    info = next(v for v in read(PARENTS) if v["seed"] == seed)
    p = root / f"dense-{seed}-512-v1"
    verify_inputs(p, info["manifest"])
    dst = temp / "slot0.pt"
    for name in ("slot0.pt", "slot0.sha256"):
        shutil.copyfile(p / name, temp / name)
        require(not (p / name).samefile(temp / name), "Aliased source")
    require(
        file_sha256(dst)
        == LATE[seed]
        == info["checkpoint"]
        == file_sha256(p / dst.name),
        "Source changed",
    )
    state = load_checkpoint(dst)
    m = state["meta"]
    require(
        read(p / "head.json") == {"slot": "slot0", "digest": digest(m)}
        and m["candidate"]["candidate_sha256"] == info["candidate"]
        and m["step"] == 32768
        and m["round"] == 512,
        "Invalid parent",
    )
    return state


def host(seed, arm, state):
    h = Host.__new__(Host)
    h.net = new_model(seed)
    h.net.load_state_dict(state["weights"])
    m = state["meta"]
    h.last = m["candidate"]
    require(identity(h.net) == h.last["candidate_sha256"], "Wrong weights")
    h.net.to("cuda")
    h.net.eval_dtype = torch.float32
    n = depth("A" if arm in POLICIES or arm in equal_practice.ARMS or arm in PATH_ARMS else arm)
    h.net.forward = partial(repeated, h.net, loops=n, backward=n)
    h.opt = make_opt(h.net, RATE)
    h.assignment = None
    if arm == "E":
        h.assignment = torch.nn.Parameter(torch.zeros(len(MATRIX), device="cuda"))
    if "assignment" in state:
        require(arm == "E", "Unexpected router")
        h.assignment.data.copy_(state["assignment"])
        h.opt.add_param_group(
            {"params": [h.assignment], "lr": 0.05, "weight_decay": 0.0}
        )
    else:
        require(arm != "E" or m["step"] == 32768, "Missing router")
    h.opt.load_state_dict(state["optimizer"])
    require(
        len(h.opt.state) >= len(list(h.net.parameters()))
        and all(float(h.opt.state[v]["step"]) == m["step"] for v in h.net.parameters()),
        "Optimizer step mismatch",
    )
    if arm == "E" and "assignment" not in state:
        h.opt.add_param_group(
            {"params": [h.assignment], "lr": 0.05, "weight_decay": 0.0}
        )
    h.step, h.round = m["step"], m["round"]
    h.peak = RATE
    h.total_steps = 32768 + STEPS * HORIZON
    h.schedule = lambda step, total, peak: peak
    h.args = SimpleNamespace(budget=4096)
    return h


def practice(h, arm, examples, root, targets=None):
    ids = [e["lesson_id"] for e in examples]
    req = {"lesson_ids": ids, "batch_size": BATCH, "steps": STEPS}
    torch.cuda.reset_peak_memory_stats()
    if arm in POLICIES or arm in equal_practice.ARMS or arm in PATH_ARMS:
        aux = None
        if arm in ascii_path_row.ALL and not arm.endswith("_plain"):
            aux = ascii_path_row.Row(h.net, arm)
            handle = h.net.layers[LAYER].qkv.register_forward_hook(aux.capture)
            h.attention_loss = aux
        elif arm in PATH_ARMS and arm.endswith("_aux"):
            aux = ascii_path_aux.Address(h.net, targets)
            handle = h.net.layers[3].register_forward_hook(aux.capture)
            h.attention_loss = aux
        try:
            h.train(req, examples, root, h.last, None)
        finally:
            if aux is not None:
                handle.remove()
                h.attention_loss = None
        row = read(root / "training.json")
        if aux is not None:
            require(not aux.pending and aux.rows == len(ids), "Incomplete supervision")
            row["row_nll" if arm in ascii_path_row.ALL else "address_nll"] = float(torch.stack(aux.losses).sum()) / (2 * len(ids))
        require(
            row["selection"] == digest(ids)
            and row["examples"] == BATCH * STEPS
            and row["labels"] == sum(sum(e["mask"]) for e in examples),
            "Practice budget mismatch",
        )
        return {**row, "tokens_per_second": row["tokens"] / row["seconds"]}
    from .ascii_contrast import contrast

    with (contrast if arm in CONTRAST_ARMS else observe)(h.net) as logs:
        aux = (
            logs(arm)
            if arm in CONTRAST_ARMS
            else Supervision(h.net, arm, logs, h.assignment)
        )
        h.attention_loss = aux
        h.train(req, examples, root, h.last, None)
        h.attention_loss = None
    cost = float(sum(aux.totals)) / len(ids) if aux.totals else None
    row = read(root / "training.json")
    require(
        row["selection"] == digest(ids)
        and row["examples"] == BATCH * STEPS
        and row["labels"] == len(ids) * 7,
        "Unmatched update",
    )
    return {
        **row,
        "auxiliary_ce": cost,
        "tokens_per_second": row["tokens"] / row["seconds"],
    }


@torch.no_grad()
def lookup(net, groups):
    net.eval()
    dev = next(net.parameters()).device
    rows = []
    stats = []
    for offset in range(0, len(groups), 4):
        pairs = [p for group in groups[offset : offset + 4] for p in group]
        x, y = materialize(pairs, dev)
        j = pairs[0][1].index(1) - 1
        with observe(net) as buf:
            logits = net(x)
            measurements = []
            for qkv in buf:
                logp, s = aligned(net, qkv, pairs)
                measurements.append(statistics(logp, s))
            stats.append(
                {
                    k: torch.stack([m[k] for m in measurements], 1)
                    for k in measurements[0]
                }
            )
        if offset == 0:
            causal = net(x[:, : j + 1])[:, -1]
            torch.testing.assert_close(causal, logits[:, j], atol=0.0002, rtol=0.0002)
            require(
                torch.equal(causal.argmax(-1), logits[:, j].argmax(-1)),
                "Noncausal first prediction",
            )
        truth = y[:, j].reshape(-1, 6)
        first = logits[:, j].softmax(-1).reshape(-1, 6, 128)
        pred = first.argmax(-1)
        px = first.gather(-1, truth[:, None, :].expand(-1, 6, 6))
        diag = px.diagonal(dim1=1, dim2=2).mean(1)
        advantage = diag - (px.sum((1, 2)) - diag * 6) / 30

        def exact(out, y=y):
            return ((out.argmax(-1) == y) | (y == -100)).all(1).reshape(-1, 6)

        ok = exact(logits)
        controls = {}
        for index in (1, 2, 7):
            with mute(net, index):
                controls[str(index)] = exact(net(x)).sum(1).tolist()
        for t, choices in enumerate(pred.tolist()):
            rows.append(
                {
                    "first": int((pred[t] == truth[t]).sum()),
                    "exact": int(ok[t].sum()),
                    "distinct": len(set(choices)),
                    "correct_p": float(diag[t]),
                    "shift": float(advantage[t]),
                    "muted": {k: v[t] for k, v in controls.items()},
                }
            )
    layers = {
        k: torch.cat([d[k] for d in stats]).double().mean(0).tolist() for k in stats[0]
    }
    return {"tables": rows, "passes": layers}


def evaluate(h, frozen, fresh, groups, previous):
    torch.cuda.reset_peak_memory_stats()
    tic = time.monotonic()

    def grade(items):
        return score(h.net, [(k, p) for k, (_, p) in items.items()], 4096)

    passed, nll = grade(frozen)
    hits, fresh_loss = grade(fresh)
    diag = lookup(h.net, groups)
    speed = decode(h.net)
    torch.cuda.synchronize()
    old = set(previous) if previous is not None else set(passed)
    success = set(passed)
    skills = {}
    for skill in sorted({v[0] for v in frozen.values()}):
        keys = {k for k, v in frozen.items() if v[0] == skill}
        extra = {k for k, v in fresh.items() if v[0] == skill}
        require(len(extra) == 8, "Incomplete fresh coverage")
        skills[skill] = {
            "total": len(keys),
            "exact": len(keys & success),
            "fresh": len(extra & set(hits)),
            "retained": len(keys & success & old),
            "lost": len((keys & old) - success),
            "gained": len((keys & success) - old),
        }
    return {
        "passed": passed,
        "fresh_ids": hits,
        "validation_nll": nll,
        "fresh_nll": fresh_loss,
        "exact": len(success),
        "fresh": len(hits),
        "skills": skills,
        "lookup": diag,
        "fresh_digest": digest(list(fresh)),
        "decode_tps": speed,
        "evaluation_seconds": time.monotonic() - tic,
        "evaluation_peak": torch.cuda.max_memory_allocated(),
    }


def atomic(path, data):
    temp = path.with_suffix(".pending")
    with temp.open("xb") as f:
        f.write(canonical(data))
        f.flush()
        os.fsync(f.fileno())
    temp.replace(path)


def committed(root, config):
    head = read(root / "head.json")
    step = head["iteration"]
    require(type(step) is int and 1 <= step <= HORIZON, "Invalid committed round")
    p = root / f"trial-{step}"
    path = p / "state.pt"
    require(not path.is_symlink() and file_sha256(path) == head["sha256"], "Bad state")
    state = load_checkpoint(path)
    meta = state["meta"]
    history = [read(root / "baseline.json")] + [
        read(root / f"trial-{i}" / "assessment.json") for i in range(1, step + 1)
    ]
    require(
        meta["contract"] == digest(config)
        and read(root / "config.json") == config
        and meta["history"] == digest(history)
        and meta["round"] == 512 + step
        and meta["step"] == 32768 + step * STEPS
        and all(
            read(root / f"trial-{i}" / "training.json")["candidate_sha256"]
            == history[i]["training"]["candidate_sha256"]
            for i in range(1, step + 1)
        )
        and head["meta"] == digest(meta),
        "Invalid continuation",
    )
    return state, history


def run(args, seed, arm, bank):
    check(args)
    planned, groups, key, frozen, panels = bank
    targets = [None] * HORIZON
    if arm in PATH_ARMS:
        policy = "rename" if arm in ascii_path_row.ALL else arm
        planned, targets = zip(*(path_practice.lessons(policy, n) for n in (1, 2)), strict=True)
    elif arm in POLICIES:
        planned = mix(planned, arm, seed, set(frozen).union(*panels))
    elif arm in equal_practice.ARMS:
        ids = {k for k, _ in equal_practice.probes()}
        require(ids.isdisjoint(set(frozen).union(*panels)), "Diagnostic overlap")
        if args.equal_replay:
            planned = equal_practice.from_bank(
                args.bank, planned, seed, set(frozen).union(*panels)
            )
        if args.block_replay:
            planned = equal_practice.blocked(planned, seed)
        planned = equal_practice.mix(planned, arm, seed, set(frozen).union(*panels))
    root = args.out / f"{seed}-{arm}"
    root.mkdir(exist_ok=True, mode=0o700)
    config = {
        "version": 1,
        "revision": args.revision,
        "seed": seed,
        "arm": arm,
        "layer": LAYER,
        "rate": RATE,
        "steps": STEPS,
        "batch": BATCH,
        "weight": 0 if arm in POLICIES or arm in equal_practice.ARMS or arm in PATH_ARMS else WEIGHT,
        "depth": depth("A" if arm in POLICIES or arm in equal_practice.ARMS or arm in PATH_ARMS else arm),
        "parent": LATE[seed],
        "hardware": torch.cuda.get_device_name(),
        "torch": str(torch.__version__),
        "bank": PIN,
        "panel": key,
        "lessons": [
            digest([[e["lesson_id"], e["mask"].hex()] for e in batch])
            for batch in planned
        ],
    }
    if arm in PATH_ARMS:
        config.update(layer=3, weight=ascii_path_aux.WEIGHT if arm.endswith("_aux") else 0,
                      path_version=path_practice.VERSION, addresses=digest(targets))
    if arm in ascii_path_row.ALL:
        config.update(layer=LAYER, weight=0 if arm.endswith("_plain") else ascii_path_row.WEIGHT, head=0)
    if args.equal_replay:
        config["replay"] = "blocked5-v1" if args.block_replay else "other20-v1"
    if (root / "head.json").exists():
        state, history = committed(root, config)
        h = host(seed, arm, state)
        torch.set_rng_state(state["rng"])
        torch.cuda.set_rng_state(state["cuda_rng"])
        del state
        require(
            score(h.net, [(k, p) for k, (_, p) in frozen.items()], 4096)[0]
            == history[-1]["passed"],
            "Replay changed",
        )
    else:
        require(not any(root.iterdir()), "Keep interrupted attempts separate")
        with tempfile.TemporaryDirectory() as tmp:
            state = parent(args.parents, seed, Path(tmp))
            h = host(seed, arm, state)
            del state
        atomic(root / "config.json", config)
        history = [evaluate(h, frozen, panels[0], groups, None)]
        if arm in POLICIES:
            history[0]["call_choice"] = decisions(h.net, frozen)
        elif arm in equal_practice.ARMS:
            history[0]["equality"] = equal_practice.assess(h.net, score)
        if arm in PATH_ARMS:
            history[0]["paths"] = ascii_path_aux.assess(h.net, score)
        if arm in ascii_path_row.ALL:
            history[0]["row_probe"] = ascii_path_row.diagnostic(h.net)
        atomic(root / "baseline.json", history[0])
    for i in range(len(history), args.until + 1):
        check(args)
        start = time.monotonic()
        d = root / f"trial-{i}"
        train = practice(h, arm, planned[i - 1], d, targets[i - 1])
        assessment = evaluate(h, frozen, panels[i], groups, history[-1]["passed"])
        if arm in PATH_ARMS:
            assessment["paths"] = ascii_path_aux.assess(h.net, score)
        if arm in ascii_path_row.ALL:
            assessment["row_probe"] = ascii_path_row.diagnostic(h.net)
        if arm in POLICIES:
            assessment["call_choice"] = decisions(h.net, frozen)
        elif arm in equal_practice.ARMS:
            assessment["equality"] = equal_practice.assess(h.net, score)
            assessment["evaluation_peak"] = torch.cuda.max_memory_allocated()
            assessment["trial_seconds"] = time.monotonic() - start
        assessment.update(
            training=train,
            assignment=None
            if h.assignment is None
            else h.assignment.detach().softmax(0).tolist(),
            peak=max(train["peak_bytes"], assessment["evaluation_peak"]),
            iteration=i,
            qualified=False,
            host_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        )
        history.append(assessment)
        atomic(d / "assessment.json", assessment)
        meta = {
            "step": h.step,
            "round": h.round,
            "candidate": h.last,
            "contract": digest(config),
            "history": digest(history),
        }
        payload = {
            "meta": meta,
            "weights": h.net.state_dict(),
            "optimizer": h.opt.state_dict(),
            "rng": torch.get_rng_state(),
            "cuda_rng": torch.cuda.get_rng_state(),
        }
        if h.assignment is not None:
            payload["assignment"] = h.assignment.detach()
        save_checkpoint(d, "state", payload, reserve(args))
        sha = file_sha256(d / "state.pt")
        require(
            (d / "state.sha256").read_text().split() == [sha, "state.pt"],
            "State changed",
        )
        atomic(
            root / "head.json", {"iteration": i, "sha256": sha, "meta": digest(meta)}
        )
        print(
            "VERIFIED",
            seed,
            arm,
            i,
            train["candidate_sha256"],
            round(time.monotonic() - start, 3),
            flush=True,
        )
    committed(root, config)
    del h
    torch.cuda.empty_cache()


def main():
    p = argparse.ArgumentParser()
    for name in ("bank", "parents", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--ram-trials", action="store_true")
    p.add_argument("--equal-replay", action="store_true")
    p.add_argument("--block-replay", action="store_true")
    p.add_argument("--arms", required=True)
    p.add_argument("--seed", type=int, choices=LATE, required=True)
    p.add_argument("--until", type=int, choices=range(1, HORIZON + 1), required=True)
    p.add_argument("--revision", required=True)
    p.add_argument("--reserved-until", type=int, required=True)
    args = p.parse_args()
    if args.arms in PATH_ARMS or "," in args.arms:
        args.arms = args.arms.split(",")
    require(not args.block_replay or args.equal_replay, "Blocking requires replay")
    require(
        not args.equal_replay or set(args.arms) <= set(equal_practice.ARMS),
        "Replay requires equality arms",
    )
    require(
        len(args.revision) == 40
        and all(c in "0123456789abcdef" for c in args.revision),
        "Specify revision",
    )
    require(
        args.arms
        and set(args.arms)
        <= set(ARMS)
        | set(ROW_ARMS)
        | set(CONTRAST_ARMS)
        | set(POLICIES)
        | set(PATH_ARMS)
        | set(equal_practice.ARMS)
        and len(args.arms) == len(set(args.arms)),
        "Unknown or repeated arm",
    )
    require(
        args.out.is_dir()
        and not any(
            args.out.resolve().is_relative_to(p.resolve())
            for p in (args.bank, args.parents)
        ),
        "Separate output required",
    )
    require(
        os.environ.get("CUDA_VISIBLE_DEVICES") and torch.cuda.device_count() == 1,
        "Isolated GPU required",
    )
    torch.cuda.set_per_process_memory_fraction(0.65)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.set_float32_matmul_precision("highest")
    bank = corpus(args.bank)
    for arm in args.arms:
        run(args, args.seed, arm, bank)


if __name__ == "__main__":
    main()
