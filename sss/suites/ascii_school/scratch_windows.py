"""Offline comparisons of balanced full-weight jobs. Never read the private test bank."""

import csv
from pathlib import Path
from statistics import mean, median

from . import SKILLS
from .dense_windows import windows
from .residual_report import HASH, read, require

SEEDS = (4201, 4202, 4203)
Q4 = ("q4-master", "q4-direct", "q4-stream")
MODES = ("bf16", *Q4)
LOW = ("q1-sum4", "q2-sum4", "q4-sum4")
Q3 = ("q3-sum4", "q3-sum8", "q3-bf16", "q3-fp32")


def provenance(report, methods=Q4):
    require(methods in (Q4, LOW, Q3), "Unknown cohort")
    size = len(methods) * len(SEEDS)
    runs = report["runs"]
    require(
        len(runs) == size
        and {(r["seed"], r["mode"]) for r in runs}
        == {(s, m) for s in SEEDS for m in methods},
        "Missing or repeated seed",
    )
    for r in runs:
        require(
            all(
                HASH.fullmatch(r[k])
                for k in (
                    "initial",
                    "packed_initial",
                    "schedule",
                    "contract",
                    "endpoint",
                    "checkpoint",
                    "records",
                )
            ),
            "Malformed provenance",
        )
    require(
        len({r["initial"] for r in runs}) == 3
        and len({r["checkpoint"] for r in runs}) == size,
        "Duplicate state",
    )
    for seed in SEEDS:
        group = [r for r in runs if r["seed"] == seed]
        for key in ("initial", "schedule"):
            require(len({r[key] for r in group}) == 1, "Unpaired " + key)
        by_width = {}
        for r in group:
            width = r["mode"].split("-")[0]
            require(
                by_width.setdefault(width, r["packed_initial"]) == r["packed_initial"],
                "Unpaired packed_initial",
            )
        require(
            len(set(by_width.values())) == len(by_width),
            "Repeated packed state across widths",
        )
    return {(r["mode"], r["seed"]): r for r in runs}


def read_rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def review(folder, methods=Q4):
    folder = Path(folder)
    proof = read(folder / "proofs.json")
    verified = provenance(proof, methods)
    modes = ("bf16", *methods)
    size = len(modes) * len(SEEDS)
    ref = folder.parent / "uniform256"
    raw = read_rows(folder / "summary.csv")
    summ = {(v["mode"], int(v["seed"])): v for v in raw}
    require(len(summ) == len(raw) == size, "Missing totals")
    stable = {}
    for v in read_rows(ref / "stability.csv") + read_rows(folder / "stability.csv"):
        mode = v.get("mode") or ("bf16" if v["schedule"] == "uniform" else None)
        if mode is None:
            continue
        key = mode, int(v["seed"]), v["skill"]
        require(key not in stable, "Repeated stable item")
        stable[key] = int(v["always"])
    require(len(stable) == size * 22, "Incomplete stability")
    results = {}
    budget = {}
    for mode in modes:
        src = ref if mode == "bf16" else folder / mode
        doc = windows(src, 256)
        measurements = read_rows(src / "rounds.csv")
        endpoints = []
        for seed in SEEDS:
            d = summ[mode, seed]
            vals = [v for v in measurements if int(v["seed"]) == seed]
            last = vals[-1]
            for v in vals:
                i = int(v["round"])
                require(
                    budget.setdefault((seed, i), v["tokens"]) == v["tokens"],
                    "Exposures differ",
                )
            require(
                d["exact"] == last["exact"]
                and d["fresh"] == last["fresh"]
                and d["tokens"] == last["tokens"]
                and d["seconds"] == last["seconds"],
                "Wrong endpoint",
            )
            require(
                float(d["peak_bytes"])
                == max(float(v["memory_gib"]) * 2**30 for v in vals),
                "Wrong allocation",
            )
            require(
                int(d["stable16"])
                == stable[mode, seed, "overall"]
                == sum(stable[mode, seed, k] for k in SKILLS),
                "Stability mismatch",
            )
            for metric in (
                "exact",
                "fresh",
                "lost",
                "retained",
                "gained",
                "validation_loss",
                "fresh_loss",
                "train_loss",
            ):
                require(
                    float(d[metric + "_mean16"])
                    == mean(float(v[metric]) for v in vals[-16:]),
                    "Wrong window",
                )
            require(
                float(d["training_tps"]) == int(last["tokens"]) / float(last["seconds"])
                and float(d["decode_median"])
                == median(float(v["decode_tps"]) for v in vals[-16:]),
                "Throughput mismatch",
            )
            endpoints.append(
                dict(
                    seed=seed,
                    mode=mode,
                    checkpoint=verified.get((mode, seed), {}).get("checkpoint"),
                    **{
                        k: float(v) if v else None
                        for k, v in d.items()
                        if k not in ("seed", "mode")
                    },
                )
            )
        results[mode] = dict(**doc, endpoints=endpoints)
    return results
