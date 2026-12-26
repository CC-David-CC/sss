"""Bounded matched fixed-route comparison. Held-out scoring is a separate command."""

import argparse
import json
from pathlib import Path
import shutil
from statistics import mean

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.dnpa_generalization import independent_panels, panel_ids
from .dnpa_context import Training, clock
from .dnpa_probe import development, identity, intervene
from .dnpa_student import batch
from .dnpa_train import schedule, score

ARMS = ("bp", "zero", "dni", "context", "shifted", "early", "dropout", "scale", "noise")
SEEDS = (6201, 6202, 6203)
CHECKS = (0, 24, 48, 96, 192, 384)


def write(path, data):
    with path.open("x") as out:
        json.dump(data, out, allow_nan=False, sort_keys=True)
        out.write("\n")


def save(path, state, reserve):
    if shutil.disk_usage(path.parent).free < reserve + 64_000_000:
        raise RuntimeError("Checkpoint reserve reached")
    with path.open("xb") as out:
        torch.save(state, out)
    return file_sha256(path)


def read(path, checksum):
    if file_sha256(path) != checksum:
        raise ValueError("Checkpoint digest mismatch")
    return torch.load(path, weights_only=True, map_location="cpu")


def minibatch(data, indices):
    return {k: v.index_select(0, indices) for k, v in data.items()}


def full_match(x, y):
    if type(x) is not type(y):
        return False
    if isinstance(x, torch.Tensor):
        return x.dtype == y.dtype and torch.equal(x.cpu(), y.cpu())
    if isinstance(x, dict):
        return x.keys() == y.keys() and all(full_match(v, y[k]) for k, v in x.items())
    if isinstance(x, (list, tuple)):
        return len(x) == len(y) and all(full_match(a, b) for a, b in zip(x, y))
    return x == y


def calibrate(root, groups, ids, practice, device, reserve):
    # Split and restore both candidates. Compare to uninterrupted runs including
    # all optimizer buffers and both RNGs, before any held-out scoring.
    data = batch(groups["calibration"], device)
    pairs = development(groups["calibration"], device)
    seed = 6199
    order = schedule(seed, len(groups["practice"]), 96)
    indices = torch.tensor(order, device=device)
    results = []
    for rate in (.1, .3):
        start = clock(device)
        spec = dict(seed=seed, arm="dropout", dropout=rate, panels=ids, order=digest(order))
        ref = Training(seed, "dropout", device, rate)
        for idx in indices:
            ref.update(minibatch(practice, idx))
        expected = ref.snapshot(spec)
        split = Training(seed, "dropout", device, rate)
        for idx in indices[:48]:
            split.update(minibatch(practice, idx))
        path = root / f"calibration-{rate}.pt"
        checksum = save(path, split.snapshot(spec), reserve)
        del split
        tick = clock(device)
        resumed = Training(seed, "dropout", device, rate)
        resumed.restore(read(path, checksum), spec, 48)
        restart_s = clock(device) - tick
        for idx in indices[resumed.cursor:]:
            resumed.update(minibatch(practice, idx))
        if not full_match(expected, resumed.snapshot(spec)):
            raise ValueError("Split run differs from uninterrupted training")
        metrics, _ = score(resumed.student, data, "fixed")
        edits, all_correct = intervene(resumed.student, "fixed", *pairs)
        results.append(dict(rate=rate, metrics=metrics, groups=int(all_correct.sum()), edits=edits,
                            student=identity(resumed.student), predictor=identity(resumed.predictor),
                            split_sha256=checksum, exact_restart=True, restart_s=restart_s,
                            elapsed=clock(device) - start))
    best = min(results, key=lambda x: (-x["groups"], x["metrics"]["nll"], x["rate"]))
    report = dict(panels=ids, candidates=results, rate=best["rate"], seed=seed, order=digest(order))
    write(root / "calibration.json", report)
    return report


def validate_calibration(root, ids):
    report = json.loads((root / "calibration.json").read_text())
    rows = report["candidates"]
    if (report["panels"] != ids or [r["rate"] for r in rows] != [.1, .3]
            or not all(r["exact_restart"] for r in rows)
            or report["rate"] != min(rows, key=lambda r: (-r["groups"], r["metrics"]["nll"], r["rate"]))["rate"]):
        raise ValueError("Invalid regularization selection")
    for r in rows:
        if file_sha256(root / f"calibration-{r['rate']}.pt") != r["split_sha256"]:
            raise ValueError("Changed calibration state")
    return report


def train(root, seed, arm, inputs, ids, rate, device, reserve):
    path = root / f"{seed}-{arm}"
    path.mkdir()
    practice, validation = inputs
    order = schedule(seed, len(practice["facts"]), CHECKS[-1])
    indices = torch.tensor(order, device=device)
    fit = {k: v[:192] for k, v in practice.items()}
    dropout = rate if arm == "dropout" else 0.
    # Exercise every treatment's kernels outside the timed comparison.
    warm = Training(seed, arm, device, dropout)
    for idx in indices[:3]:
        warm.update(minibatch(practice, idx))
    score(warm.student, validation, "fixed")
    del warm
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    start = clock(device)
    run = Training(seed, arm, device, dropout)
    spec = dict(seed=seed, arm=arm, device=device, torch=str(torch.__version__),
                panels=ids, steps=CHECKS[-1], order=digest(order), dropout=dropout,
                predictor_params=sum(p.numel() for p in run.predictor.parameters()),
                student_params=sum(p.numel() for p in run.student.parameters()))
    rows, updates = [], []
    for step in CHECKS:
        while run.cursor < step:
            updates.append(run.update(minibatch(practice, indices[run.cursor])))
        probe = clock(device)
        validation_score, _ = score(run.student, validation, "fixed")
        fit_score, _ = score(run.student, fit, "fixed")
        mark = clock(device)
        state = run.snapshot(spec, restart=step == CHECKS[-1])
        checksum = save(path / f"step-{step}.pt", state, reserve)
        row = dict(step=step, validation=validation_score, fit=fit_score, sha256=checksum,
                   student=identity(run.student), predictor=identity(run.predictor),
                   validation_s=mark - probe, checkpoint_s=clock(device) - mark,
                   wall_s=clock(device) - start,
                   times={k: sum(u[k] for u in updates) for k in
                          ("elapsed", "predict", "fit", "downstream", "early_update")},
                   early_steps=sum(u["upstream_first"] for u in updates),
                   mean_up_norm=mean(u["up_norm"] for u in updates) if updates else None,
                   train_nll=mean(u["nll"] for u in updates[-24:]) if updates else None)
        if device == "cuda":
            row["peak"] = torch.cuda.max_memory_allocated()
        rows.append(row)
        write(path / f"receipt-{step}.json", row)
    write(path / "curve.json", dict(spec=spec, rows=rows))
    print(seed, arm, [r["validation"]["correct"] for r in rows],
          round(rows[-1]["wall_s"], 3), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("stage", choices=["calibrate", "train"])
    p.add_argument("--seed", type=int, choices=SEEDS)
    p.add_argument("--arms", choices=ARMS, nargs="+")
    p.add_argument("--device", choices=("cuda", "cpu"), default="cpu")
    p.add_argument("--reserve", type=int, required=True)
    args = p.parse_args()
    if args.reserve < 0 or (args.stage == "train" and args.seed is None):
        p.error("Set a nonnegative reserve in bytes and a training seed")
    device, root = args.device, args.root
    torch.use_deterministic_algorithms(True)
    if device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    groups = independent_panels()
    ids = panel_ids(groups)
    practice = batch(groups["practice"], device)
    if args.stage == "calibrate":
        root.mkdir()
        report = calibrate(root, groups, ids, practice, device, args.reserve)
        print("Calibration", [(r["rate"], r["groups"], r["exact_restart"]) for r in report["candidates"]])
        return
    selected = validate_calibration(root, ids)
    inputs = practice, batch(groups["validation"], device)
    offset = 3 * SEEDS.index(args.seed)
    for arm in args.arms or (ARMS[offset:] + ARMS[:offset]):
        train(root, args.seed, arm, inputs, ids, selected["rate"], device, args.reserve)


if __name__ == "__main__":
    main()
