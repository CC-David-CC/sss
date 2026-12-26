"""Matched routing evidence. Publish aggregates only."""

import argparse
import json
from pathlib import Path
from random import Random

from sss.records import digest
from .dnpa_comparison import paired
from .dnpa_generalization import panel_ids
from .dnpa_routes import routing_panels

ARMS = ("router", "decoder", "producer", "joint", "router_ce0", "joint_ce0", "token")
SEEDS = (6201, 6202, 6203)
STEPS = (0, 48, 96, 192, 288, 384)
PANELS = ("heldout", "long")


def order(seed):
    rng = Random(f"dnpa-schedule-v1/{seed}")
    indices = []
    for _ in range(8):
        epoch = rng.sample(range(1536), 1536)
        indices.extend(epoch[i:i+32] for i in range(0, 1536, 32))
    return digest(indices)


def validate(run, seed, arm, ids):
    training = run["training"]
    spec = training["spec"]
    if (spec["panels"] != ids or spec["order"] != order(seed)
            or (spec["seed"], spec["arm"]) != (seed, arm)):
        raise ValueError("Mismatched schedule or panel")
    if arm != "token" and spec["parent"] != training["rows"][0]["student"]:
        raise ValueError("Wrong parent")
    for t, obs, step in zip(training["rows"], run["observations"], STEPS, strict=True):
        if t["step"] != step or obs["step"] != step:
            raise ValueError("Mismatched checkpoint")
        for panel in PANELS:
            h = obs[panel]
            for mask, count, size in (("answers_mask", "correct", 384), ("groups_mask", "all_correct", 192)):
                if (len(h[mask]) != size or any(type(v) is not int or v not in (0, 1) for v in h[mask])
                        or sum(h[mask]) != h[count]):
                    raise ValueError("Invalid scores")
            if (h["count"] != 384 or sum(h["by_hop"]) != h["correct"] or len(h["edits"]) != 8
                    or h["edits"]["relation"]["both"] != h["both"]):
                raise ValueError("Unmatched pair or hop counts")
            for i, flag in enumerate(h["groups_mask"]):
                if flag and not all(h["answers_mask"][2*i:2*i+2]):
                    raise ValueError("Spurious group success")
            if arm != "token":
                checks = h["checks"]
                if (h["correct"] != checks["correct_with_route"] + checks["correct_without_route"]
                        or h["routes"] < checks["correct_with_route"]):
                    raise ValueError("Route mismatch")


def retained(run, panel, unit):
    rows = run["observations"]
    return [int(not a and b and c) for a, b, c in zip(
        *(rows[i][panel][unit + "_mask"] for i in (0, 3, 5)), strict=True)]


def report(runs):
    result = {}
    for arm in ARMS:
        result[arm] = []
        for seed in SEEDS:
            run = runs[seed, arm]
            train = run["training"]
            times = sum(row[k]["probe_s"] for row in run["observations"] for k in PANELS)
            wall = train["wall_s"] + times
            row = dict(spec=train["spec"], wall_s=train["wall_s"], probes_s=times,
                       peak=train["peak"] if arm != "token" else train["rows"][-1]["peak"])
            for k in PANELS:
                end = run["observations"][-1][k]
                a, g = (sum(retained(run, k, unit)) for unit in ("answers", "groups"))
                row[k] = dict(correct=end["correct"], groups=end["all_correct"], routes=end.get("routes"),
                              kept_answers=a, kept_groups=g, answers_per_s=a / wall, groups_per_s=g / wall)
            result[arm].append(row)
    effects = {}
    for a, b in (("router", "router_ce0"), ("joint", "joint_ce0"), ("joint", "router"),
                 ("producer", "router"), ("decoder", "router")):
        effects[a + "-" + b] = {}
        for k in PANELS:
            deltas = []
            for s in SEEDS:
                left, right = (retained(runs[s, name], k, "groups") for name in (a, b))
                deltas.append([x - y for x, y in zip(left, right, strict=True)])
            effects[a + "-" + b][k] = paired(deltas)
    return dict(results=result, effects=effects)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    ids = panel_ids(routing_panels())
    runs = {}
    for seed in SEEDS:
        for arm in ARMS:
            path = f"{seed}-{arm}" if arm != "token" else f"token-{seed}"
            data = json.loads((args.root / path / "replay.json").read_text())
            validate(data, seed, arm, ids)
            runs[seed, arm] = data
        if len({runs[seed, a]["training"]["spec"]["parent"] for a in ARMS[:-1]}) != 1:
            raise ValueError("Inconsistent starting point")
    output = report(runs)
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(output, out, indent=2, allow_nan=False)
        out.write("\n")
    fields = ("count", "correct", "both", "by_hop", "edits", "all_correct", "probe_s", "nll",
              "controls", "checks", "routes", "passes")
    with (args.out / "curves.jsonl").open("x") as out:
        for (seed, arm), run in runs.items():
            for t, obs in zip(run["training"]["rows"], run["observations"], strict=True):
                row = dict(seed=seed, arm=arm, step=t["step"], training=t)
                for k in PANELS:
                    row[k] = {f: obs[k][f] for f in fields if f in obs[k]}
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
