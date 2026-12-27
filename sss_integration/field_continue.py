"""Continue the two compact readers with ordinary practice or one of two paired curricula."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.field_practice import (
    ARMS,
    BATCH,
    PANELS,
    UPDATES,
    VERSION,
    changed_groups,
    groups,
)
from sss.suites.episodic_memory.lexicon import LEX, WIDTH, packed
from sss.suites.episodic_memory.worlds import VERSION as ORIGINAL

from .dnpa_probe import identity
from .episodic_memory import POINTS, learn, setup, sync
from .episodic_probe import counts, fingerprint, flags, panels
from .field_probe import flattened, free, isolated, outside, prefix_counts
from .structured_horizon import restore, snapshot, store

MODE = "compact"
PARENTS = {
    "packet": "e3d1ef9d8593e4301909c3003653e55eb3fd581ea5aea66cfbeddbab8f09edeb",
    "sequence": "4f73bc2de3818682e1ae8fb6791ed7637a7eb0cd93a2a606e7a084dfad16debc",
}
RECEIPT = "d213794fb9e1ed46bb2da8d7d6fd6da9b86c1309b1ab4309ea4669158e4d806c"
GRID = (
    0,
    8,
    16,
    32,
    64,
    128,
    256,
    384,
    512,
    768,
    1024,
    1536,
    2048,
    3072,
    4096,
    6144,
    8192,
    9216,
    UPDATES,
)
LIVE = (0, 32, 128, 512, 1536, 3072, 6144, 9216, UPDATES)
FULL = (0, 6144, UPDATES)


def data_for(root, arm, mini):
    receipt = root / "receipt.json"
    if arm not in ARMS or not mini and file_sha256(receipt) != RECEIPT:
        raise ValueError("Unregistered practice")
    meta = json.loads(receipt.read_bytes())
    n = 16 if mini else UPDATES
    expected = (VERSION, MODE, n, BATCH, WIDTH, digest(LEX), 2 * n * BATCH * WIDTH)
    if (
        tuple(meta[k] for k in ("version", "mode", "updates", "batch", "width", "lex", "bytes_per_arm"))
        != expected
        or meta["totals"]["together"] != meta["totals"]["apart"]
    ):
        raise ValueError("Different training design")
    path = root / arm
    if (
        path.is_symlink()
        or path.stat().st_size != expected[-1]
        or file_sha256(path) != meta["pins"][arm]
    ):
        raise ValueError("Changed training data")
    return np.memmap(path, mode="r", dtype="<u2").reshape(n, BATCH, WIDTH), meta


def inputs(mini):
    n = 1 if mini else 32
    bank = {name: list(groups(name, n)) for name in PANELS}
    bank["changed"] = list(changed_groups(n))
    old = panels(1 if mini else 8)
    return bank, old


def measurement(net, bank, old, device, live, full):
    net.eval()
    baseline = old["atomic"]
    score = counts(flags(net, [packed(t, MODE) for _, t in baseline], device), baseline)
    result = dict(familiar=score["exact"], prefix=prefix_counts(net, bank["fresh"], MODE, device))
    hits = []
    if live:
        result.update(
            free=free(net, bank["fresh"], MODE, device, collect=hits),
            second=isolated(net, bank["fresh"], MODE, device),
        )
        if sum(hits) != result["free"]["exact"]["strict"]:
            raise ValueError("Inconsistent group accounting")
    if full:
        result["extra"] = {
            k: free(net, bank[k], MODE, device) for k in ("changed", "wording", "schema")
        }
        result["outside"] = outside(net, old["composition"], MODE, device)
    return result, hits


def check_optimizer(opt, expected):
    expected_states = set(p for g in opt.param_groups for p in g["params"] if p.requires_grad)
    if set(opt.state) != expected_states or any(int(s["step"]) != expected for s in opt.state.values()):
        raise ValueError("Optimizer history changed")
    if len(opt.param_groups) != 1:
        raise ValueError("Optimizer groups changed")
    g = opt.param_groups[0]
    if (g["lr"], g["betas"], g["weight_decay"]) != (0.0003, (0.9, 0.95), 0.01):
        raise ValueError("Optimizer recipe changed")


def start_and_design(source, arch, arm, meta, bank, old, net, device, mini):
    prior = json.loads((source / "run.json").read_bytes())
    checksum = prior["checkpoint"]
    steps = [0, 2] if mini else list(POINTS)
    if (not mini and checksum != PARENTS[arch]) or [r["step"] for r in prior["rows"]] != steps:
        raise ValueError("Wrong parent stream")
    parent = dict(
        version=ORIGINAL,
        arch=arch,
        mode=MODE,
        seed=7701,
        batch=BATCH,
        repeat=False,
        initial=identity(net),
        parameters=sum(p.numel() for p in net.parameters()),
        device=device,
        torch=str(torch.__version__),
        inputs=[tuple(v) for v in prior["design"]["inputs"]],
        panels=fingerprint(old),
        lex=digest(LEX),
        grid=list(POINTS),
        optimizer="story_dialogue.adam",
        warmup=128,
    )
    if json.loads(json.dumps(parent)) != prior["design"]:
        raise ValueError("Wrong parent design")
    series = (0, 8, 16) if mini else GRID
    design = dict(
        version=VERSION,
        arm=arm,
        arch=arch,
        mode=MODE,
        base=steps[-1],
        checkpoint=checksum,
        parent_model=prior["rows"][-1]["model"],
        seed=7701,
        batch=BATCH,
        parameters=parent["parameters"],
        torch=str(torch.__version__),
        device=device,
        schedule=list(series),
        live=[0, 8, 16] if mini else list(LIVE),
        full=[16] if mini else list(FULL),
        n=len(bank["fresh"]),
        mini=mini,
        panels=fingerprint({k: flattened(v) for k, v in bank.items()}),
        original=parent["panels"],
        inputs=meta["pins"][arm],
        data=digest(meta),
    )
    return prior, parent, design


def run(
    source,
    data,
    dest,
    arch,
    arm,
    *,
    stop=UPDATES,
    resume=None,
    pin=None,
    mini=False,
    memory_fraction=None,
):
    """Only the CLI's full-size continuations can supply study measurements."""
    if (
        arch not in PARENTS
        or arm not in ARMS
        or bool(resume) != bool(pin)
        or stop not in ((8, 16) if mini else (32, 1536, 3072, 6144, 9216, UPDATES))
    ):
        raise ValueError("Invalid arm or boundary")
    started = perf_counter()
    device = "cpu" if mini else "cuda"
    torch.use_deterministic_algorithms(True)
    if not mini:
        if torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported():
            raise ValueError("One BF16 GPU required")
        if memory_fraction is not None:
            if not 0 < memory_fraction <= 1:
                raise ValueError("Invalid memory fraction")
            torch.cuda.set_per_process_memory_fraction(memory_fraction)
    batches, meta = data_for(data, arm, mini)
    bank, old = inputs(mini)
    net, opt = setup(arch, 7701, device, mini)
    prior, parent, design = start_and_design(source, arch, arm, meta, bank, old, net, device, mini)
    if resume:
        state = restore(resume, pin, net, opt, design, False, device)
        cursor = state["rows"][-1]["step"]
        if cursor >= stop or [v["step"] for v in state["rows"]] != [
            j for j in design["schedule"] if j <= cursor
        ]:
            raise ValueError("Nonincreasing or incomplete restart")
        state.setdefault("restarts", []).append([cursor, pin])
    else:
        original = restore(
            source / "endpoint.pt", design["checkpoint"], net, opt, parent, False, device
        )
        if json.loads(json.dumps(original, allow_nan=False)) != {
            k: v for k, v in prior.items() if k not in ("peak", "checkpoint", "elapsed")
        }:
            raise ValueError("Unsealed parent history")
        state = dict(design=design, rows=[], private={})
        cursor = 0
    check_optimizer(opt, design["base"] + cursor)
    dest.mkdir(mode=0o700)
    tokens, labels, positions, elapsed = 0, 0, 0, 0.0
    if state["rows"]:
        previous = state["rows"][-1]
        tokens, labels, positions, elapsed = (
            previous[k] for k in ("tokens", "labels", "positions", "train_s")
        )
    for step in design["schedule"]:
        if step > stop or step < cursor or step == cursor and state["rows"]:
            continue
        tick = sync(device)
        net.train()
        total = torch.zeros((), device=device)
        for i in range(cursor, step):
            loss, used, target, work = learn(net, opt, batches[i], device)
            total.add_(loss)
            tokens += used
            labels += target
            positions += work
        elapsed += sync(device) - tick
        opt.zero_grad(set_to_none=True)
        probe = perf_counter()
        model = identity(net)
        scores, hits = measurement(
            net, bank, old, device, step in design["live"], step in design["full"]
        )
        if hits:
            if state["private"]:
                prev = state["private"]["last"]
                if len(prev) != len(hits):
                    raise ValueError("Different reference panel")
                scores["retained"] = sum(a and b for a, b in zip(prev, hits, strict=True))
            state["private"]["last"] = hits
            if step == (8 if mini else 6144):
                state["private"]["mid"] = hits
            if step == design["schedule"][-1]:
                scores["kept_both"] = sum(
                    a and b for a, b in zip(state["private"]["mid"], hits, strict=True)
                )
        if step == 0 and (
            model != design["parent_model"]
            or scores["familiar"] != prior["rows"][-1]["scores"]["atomic"]["exact"]
        ):
            raise ValueError("Changed parent prediction")
        row = dict(
            step=step,
            examples=step * BATCH,
            tokens=tokens,
            labels=labels,
            positions=positions,
            loss=total.item() / (step - cursor) if step else None,
            train_s=elapsed,
            probe_s=sync(device) - probe,
            model=model,
            scores=scores,
        )
        state["rows"].append(row)
        with (dest / f"step-{step}.json").open("x") as f:
            print(json.dumps(row, allow_nan=False), file=f)
        print(
            "step",
            step,
            "prefix",
            scores["prefix"]["path"]["strict"],
            "live",
            scores.get("free", {}).get("exact", {}).get("strict"),
            "training",
            round(elapsed, 2),
            flush=True,
        )
        cursor = step
    if cursor != stop or (stop == len(batches) and [tokens, labels, positions] != meta["totals"][arm]):
        raise ValueError("Wrong cursor or consumed data")
    check_optimizer(opt, design["base"] + cursor)
    checkpoint = store(dest / "endpoint.pt", snapshot(net, opt, design, state, device))
    record = {k: v for k, v in state.items() if k != "private"}
    record.update(
        checkpoint=checkpoint,
        elapsed=perf_counter() - started,
        peak=0 if mini else torch.cuda.max_memory_allocated(),
    )
    with (dest / "run.json").open("x") as f:
        print(json.dumps(record, allow_nan=False), file=f)
    return record


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("arch", choices=PARENTS)
    p.add_argument("arm", choices=ARMS)
    p.add_argument("--stop", type=int, default=UPDATES)
    p.add_argument("--resume", type=Path)
    p.add_argument("--pin")
    p.add_argument("--memory-fraction", type=float)
    run(**vars(p.parse_args()))
