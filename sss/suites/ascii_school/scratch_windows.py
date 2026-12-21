"""Offline comparisons of balanced full-weight jobs. Never read the private test bank."""

from pathlib import Path
from statistics import mean, median
import csv
from .dense_windows import windows
from .residual_report import HASH, require, read
from . import SKILLS

SEEDS = (4201, 4202, 4203)
Q4 = ("q4-master", "q4-direct", "q4-stream")
MODES = ("bf16", *Q4)


def provenance(report):
    runs = report["runs"]
    require(
        len(runs) == 9
        and {(r["seed"], r["mode"]) for r in runs}
        == {(s, m) for s in SEEDS for m in Q4},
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
        and len({r["checkpoint"] for r in runs}) == 9,
        "Duplicate state",
    )
    for seed in SEEDS:
        group = [r for r in runs if r["seed"] == seed]
        for key in ("initial", "packed_initial", "schedule"):
            require(len({r[key] for r in group}) == 1, "Unpaired " + key)
    return {(r["mode"], r["seed"]): r for r in runs}


def read_rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def review(folder):
    folder = Path(folder)
    proof = read(folder / "proofs.json")
    verified = provenance(proof)
    ref = folder.parent / "uniform256"
    raw = read_rows(folder / "summary.csv")
    summ = {(v["mode"], int(v["seed"])): v for v in raw}
    require(len(summ) == len(raw) == 12, "Missing totals")
    stable = {}
    for v in read_rows(ref / "stability.csv") + read_rows(folder / "stability.csv"):
        mode = v.get("mode") or ("bf16" if v["schedule"] == "uniform" else None)
        if mode is None:
            continue
        key = mode, int(v["seed"]), v["skill"]
        require(key not in stable, "Repeated stable item")
        stable[key] = int(v["always"])
    require(len(stable) == 12 * 22, "Incomplete stability")
    results = {}
    budget = {}
    for mode in MODES:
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
