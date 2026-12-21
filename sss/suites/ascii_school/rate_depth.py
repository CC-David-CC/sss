"""Matched 2 x 2 early screen. Treat repetitions within seed as dependent."""

from math import isfinite
from statistics import mean

from .depth_review import check_rounds
from .residual_report import HASH, require

RATES = {"base": 0.00055, "quarter": 0.0001375}
SEEDS = (4201, 4202, 4203)
DEVICE = "NVIDIA GeForce RTX 3070"


def match(runs, seed):
    require(seed in SEEDS and len(runs) == 4, "Need a complete seed and four cells")
    grouped = {}
    contract = None
    for run in runs:
        d = run["depth"]
        require(
            run["seed"] == seed
            and d["device"] == DEVICE
            and d["precision"] == "fp32"
            and d["physical"] == 8
            and d["input"] == "add at every pass"
            and d["forward"] == 2
            and d["backward"] in (1, 2)
            and d["peak_lr"] in RATES.values()
            and all(HASH.fullmatch(run[k]) for k in ("initial", "checkpoint")),
            "Wrong seed, model or platform",
        )
        key = (d["peak_lr"], d["backward"])
        require(key not in grouped, "Repeated cell")
        rows = run["rounds"]
        check_rounds(rows)
        signature = (run["initial"], [(r["paired"], r["tokens"]) for r in rows])
        if contract is None:
            contract = signature
        require(
            signature == contract, "Different examples, initialization or token count"
        )
        last = 0
        for row in rows:
            require(
                all(
                    isfinite(row[k]) and row[k] > 0
                    for k in (
                        "training_peak",
                        "evaluation_peak",
                        "training_tps",
                        "decode_tps",
                        "train_loss",
                        "validation_loss",
                        "seconds",
                    )
                )
                and row["seconds"] > last
                and row["peak"] == max(row["training_peak"], row["evaluation_peak"]),
                "Invalid resource or loss observation",
            )
            last = row["seconds"]
        grouped[key] = mean(r["fresh"] for r in rows)
    change = [grouped[RATES["quarter"], k] - grouped[RATES["base"], k] for k in (1, 2)]
    return {
        "seed": seed,
        "k1_change": change[0],
        "k2_change": change[1],
        "interaction": change[0] - change[1],
    }


def summary(runs):
    require(len(runs) == 12, "Incomplete study")
    by_seed = [match([r for r in runs if r["seed"] == s], s) for s in SEEDS]
    require(len({r["initial"] for r in runs}) == 3, "Initializations were reused")
    return {
        "by_seed": by_seed,
        "mean": {
            k: mean(r[k] for r in by_seed)
            for k in ("k1_change", "k2_change", "interaction")
        },
    }
