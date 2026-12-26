"""Reduce the synchronous pilot to public counts, never per-table outcomes."""

import argparse
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import mean

SEEDS = (6101, 6102, 6103)
ARMS = ("fixed-bp", "fixed-dni", "fixed-conditioned", "fixed-zero", "ste-bp", "ste-conditioned")
STEPS = list(range(0, 193, 24))


def validate(runs):
    index = {}
    split = None
    for run in runs:
        c = run["config"]
        key = (c["seed"], c["selector"] + "-" + c["arm"])
        if key in index or c["steps"] != 192 or c["params"] != 3065152 or c["extra"] != 82560:
            raise ValueError("Duplicate or incompatible pilot")
        if split is None:
            split = c["panels"]
        if c["panels"] != split or len(set(split.values())) != 3:
            raise ValueError("Wrong panels")
        for collection in ("curve", "heldout"):
            if [m["step"] for m in run[collection]] != STEPS:
                raise ValueError("Incomplete curve")
        for m in run["heldout"]:
            for label, count, size in (("answers", "correct", 384), ("groups", "all_correct", 192)):
                mask = m[label + "_mask"]
                if (len(mask) != size or any(type(b) is not int or b not in (0, 1) for b in mask)
                        or sum(mask) != m[count]):
                    raise ValueError("Incorrect held-out denominator or total")
            if m["count"] != 384 or sum(m["by_hop"]) != m["correct"]:
                raise ValueError("Hop count mismatch")
        index[key] = run
    if set(index) != set(product(SEEDS, ARMS)):
        raise ValueError("Incomplete paired block")
    for seed in SEEDS:
        pairs = [index[seed, arm] for arm in ARMS]
        if len({(p["config"]["order"], p["heldout"][0]["student"],
                 p["heldout"][0]["predictor"]) for p in pairs}) != 1:
            raise ValueError("Unmatched initialization or order")
    if len({index[s, ARMS[0]]["heldout"][0]["student"] for s in SEEDS}) != 3:
        raise ValueError("Repeated seed initialization")
    return index


def retained(run, label, at=96, later=192):
    rows = {m["step"]: m[label + "_mask"] for m in run["heldout"]}
    return [int(not a and b and c) for a, b, c in zip(rows[0], rows[at], rows[later], strict=True)]


def contrast(index, coefficients):
    """Resample whole graph families jointly across arms and all three fixed seeds."""
    deltas = []
    for seed in SEEDS:
        rows = [retained(index[seed, name], "groups") for name in coefficients]
        deltas.append([sum(a * b for a, b in zip(coefficients.values(), x, strict=True))
                       for x in zip(*rows, strict=True)])
    avg = [mean(x) for x in zip(*deltas, strict=True)]
    rng = Random(6301)
    draws = sorted(sum(rng.choices(avg, k=192)) / 192 for _ in range(2000))
    return dict(counts=[sum(x) for x in deltas], rate=mean(avg), graph_interval=[draws[49], draws[1949]])


def summarize(index):
    arms = {}
    for key, run in sorted(index.items()):
        seed, arm = key
        end = run["heldout"][-1]
        time = run["curve"][-1]
        seconds = time["wall_s"] + sum(m["probe_s"] for m in run["heldout"])
        kept = sum(retained(run, "groups"))
        arms.setdefault(arm, []).append(dict(
            seed=seed, heldout=end["correct"], by_hop=end["by_hop"],
            fit=time["fit"]["correct"], validation=time["validation"]["correct"],
            groups=end["all_correct"], retained_groups=kept,
            early_groups=sum(retained(run, "groups", 48, 96)),
            retained_answers=sum(retained(run, "answers")),
            instrumented_s=seconds, groups_per_s=kept / seconds,
            training_s=time["train_s"], predictor_s=time["head_s"],
            peak_bytes=time["peak"], exact_routes=end["routes"]))
    differences = {
        "C-A": {"fixed-conditioned": 1, "fixed-bp": -1},
        "D-B": {"ste-conditioned": 1, "ste-bp": -1},
        "interaction": {"ste-conditioned": 1, "ste-bp": -1, "fixed-conditioned": -1, "fixed-bp": 1},
        "zero-A": {"fixed-zero": 1, "fixed-bp": -1},
        "dni-A": {"fixed-dni": 1, "fixed-bp": -1},
    }
    return dict(arms=arms, effects={k: contrast(index, v) for k, v in differences.items()})


def public_rows(index):
    for key, run in sorted(index.items()):
        for t, h in zip(run["curve"], run["heldout"], strict=True):
            reduced = {k: h[k] for k in (
                "correct", "routes", "nll", "both", "by_hop", "edits", "controls", "passes",
                "all_correct", "probe_s", "student", "predictor", "credit") if k in h}
            yield dict(seed=key[0], arm=key[1], step=t["step"], training=t, heldout=reduced)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("probes", nargs="+", type=Path)
    args = p.parse_args()
    index = validate([json.loads(x.read_text()) for x in args.probes])
    report = summarize(index)
    report["settings"] = [index[k]["config"] for k in sorted(index)]
    args.out.mkdir(exist_ok=False)
    (args.out / "summary.json").write_text(json.dumps(report, allow_nan=False, indent=2) + "\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for row in public_rows(index):
            out.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
