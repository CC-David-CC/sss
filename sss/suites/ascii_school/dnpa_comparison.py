"""Paired regularization comparisons from replay receipts, without raw masks."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

SEEDS = (6201, 6202, 6203)
ARMS = ("bp", "zero", "dni", "context", "shifted", "early", "dropout", "scale", "noise")
STEPS = (0, 24, 48, 96, 192, 384)


def verify(runs, calibration):
    index = {}
    for record in runs:
        spec = record["training"]["spec"]
        seed, arm = spec["seed"], spec["arm"]
        if ((seed, arm) in index or spec["panels"] != calibration["panels"]
                or spec["dropout"] != (calibration["rate"] if arm == "dropout" else 0.)
                or spec["steps"] != 384 or spec["student_params"] != 3065152):
            raise ValueError("Inconsistent treatment")
        rows = {}
        last = 0.
        for t, h, step in zip(record["training"]["rows"], record["heldout"], STEPS, strict=True):
            if (t["step"] != step or h["step"] != step or h["count"] != 384
                    or t["early_steps"] != (step if arm == "early" else 0)
                    or t["wall_s"] <= last or h["probe_s"] <= 0):
                raise ValueError("Wrong checkpoint or timing")
            for name, label, size in (("answers", "correct", 384), ("groups", "all_correct", 192)):
                mask = h[name + "_mask"]
                if (len(mask) != size or any(type(x) is not int or x not in (0, 1) for x in mask)
                        or sum(mask) != h[label]):
                    raise ValueError("Invalid mask")
            last = t["wall_s"]
            rows[step] = dict(training=t, heldout=h)
        index[seed, arm] = (spec, rows)
    if set(index) != {(s, a) for s in SEEDS for a in ARMS}:
        raise ValueError("Incomplete comparison")
    for s in SEEDS:
        starts = {(spec["order"], rows[0]["training"]["student"], rows[0]["training"]["predictor"])
                  for (seed, _), (spec, rows) in index.items() if s == seed}
        if len(starts) != 1:
            raise ValueError("Unmatched starting state")
        for step in STEPS:
            for field in ("student", "predictor"):
                if index[s, "context"][1][step]["training"][field] != index[s, "early"][1][step]["training"][field]:
                    raise ValueError("Version or update order changed weights")
    if len({index[s, "bp"][1][0]["training"]["student"] for s in SEEDS}) != len(SEEDS):
        raise ValueError("Repeated initialization")
    return {k: v[1] for k, v in index.items()}


def retained(rows, name, middle=192, end=384):
    a, b, c = [rows[x]["heldout"][name + "_mask"] for x in (0, middle, end)]
    return [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]


def paired(measures):
    # Same sampled graph indices on both sides of every pair and for all seeds.
    per_graph = [mean(xs) for xs in zip(*measures, strict=True)]
    rng = Random(6200)
    draws = sorted(sum(rng.choices(per_graph, k=192)) / 192 for _ in range(2000))
    return dict(counts=list(map(sum, measures)), effect=mean(per_graph),
                graph_interval=[draws[49], draws[1949]])


def fit_match(bp, arm):
    def nll(row):
        return row["training"]["fit"]["nll"]

    candidates = [(abs(nll(bp[i]) - nll(arm[j])), -min(i, j), i, j)
                  for i in STEPS[1:] for j in STEPS[1:]]
    diff, _, i, j = min(candidates)
    if diff > .05:
        return None
    return dict(bp_step=i, step=j, bp_nll=nll(bp[i]), nll=nll(arm[j]),
                bp_groups=bp[i]["heldout"]["all_correct"], groups=arm[j]["heldout"]["all_correct"])


def summary(index):
    budgets = {s: min(index[s, a][384]["training"]["wall_s"] for a in ARMS) for s in SEEDS}
    result = {}
    for arm in ARMS:
        receipts, groups, answers = [], [], []
        for seed in SEEDS:
            rows, ref = index[seed, arm], index[seed, "bp"]
            final, train = rows[384]["heldout"], rows[384]["training"]
            step = max(i for i, row in rows.items() if row["training"]["wall_s"] <= budgets[seed])
            wall = train["wall_s"] + sum(row["heldout"]["probe_s"] for row in rows.values())
            a, g = retained(rows, "answers"), retained(rows, "groups")
            groups.append([x - y for x, y in zip(g, retained(ref, "groups"), strict=True)])
            delta = [x - y for x, y in zip(a, retained(ref, "answers"), strict=True)]
            answers.append([sum(delta[i:i + 2]) / 2 for i in range(0, len(delta), 2)])
            receipts.append(dict(seed=seed, fit=train["fit"]["correct"], fit_nll=train["fit"]["nll"],
                                 heldout=final["correct"], groups=final["all_correct"],
                                 early=sum(retained(rows, "groups", 48, 96)),
                                 kept_answers=sum(a), kept_groups=sum(g), measured_s=wall,
                                 answers_per_s=sum(a) / wall, groups_per_s=sum(g) / wall,
                                 training_wall_s=train["wall_s"], common_budget_s=budgets[seed],
                                 common_step=step, common_time_groups=rows[step]["heldout"]["all_correct"],
                                 common_time_answers=rows[step]["heldout"]["correct"],
                                 fit_match=fit_match(ref, rows)))
        result[arm] = dict(runs=receipts, groups_vs_bp=paired(groups), answer_rate_vs_bp=paired(answers))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    calibration = json.loads((args.root / "calibration.json").read_text())
    runs = [json.loads((args.root / f"{s}-{a}/replay.json").read_text()) for s in SEEDS for a in ARMS]
    index = verify(runs, calibration)
    results = summary(index)
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(arms=results, calibration=calibration,
                       contracts=[r["training"]["spec"] for r in runs]), out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for (seed, arm), rows in index.items():
            for step, row in rows.items():
                h = row["heldout"]
                public = {k: h[k] for k in ("step", "correct", "nll", "count", "by_hop", "both",
                          "edits", "controls", "passes", "geometry", "all_correct", "probe_s", "credit") if k in h}
                out.write(json.dumps(dict(seed=seed, arm=arm, step=step, training=row["training"],
                                          heldout=public), separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
