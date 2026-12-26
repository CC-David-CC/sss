"""Reduce the T3 matched scratch block and fresh lookup diagnostics separately."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.levels import validation
from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.t3_lookup import CASES, lookup_panel


SEEDS = (5211, 5212, 5213)


def read(path):
    return json.loads(path.read_bytes())


def reconcile(directory, rows, cases):
    """Recount frozen and familiar turnover by identity. Fresh panels vary by round."""
    old = set(read(directory / "baseline.json")["passed"])
    protected = old.copy()
    familiar = None
    previous = set()
    first = None
    for i, row in enumerate(rows, 1):
        data = read(directory / f"r{i:06d}/assessment.json")
        passed = set(data["passed"])
        if i == 1:
            first = set(data["selection"])
            familiar = set(data["familiar"])
        require(row["round"] == i and not row["qualified"] and passed <= cases.keys()
                and len(passed) == len(data["passed"]) and old <= cases.keys()
                and set(data["familiar"]) == familiar and familiar <= first,
                "Unmatched question identities")
        now = {key for key, (_, ok) in data["familiar"].items() if ok}
        require(sum(x[1] for x in data["fresh"].values()) == row["fresh"]
                and len(now) == row["familiar"] and len(protected - passed) == row["protected_lost"],
                "Unmatched totals")
        for name, scores in row["skills"].items():
            scope = {key for key, (skill, _) in cases.items() if name == "ascii." + skill}
            practice = {key for key, (skill, _) in data["familiar"].items() if name == skill}
            require(len(scope) == scores["frozen"] and len(practice) == 8
                    and len(scope & passed) == scores["exact"]
                    and len(scope & (protected - passed)) == data["scores"][name]["regressions"],
                    "Skill mismatch")
            scores.update(gained=len(scope & (passed - old)), retained=len(scope & old & passed),
                          lost=len(scope & (old - passed)), familiar=len(practice & now),
                          familiar_lost=len(practice & (previous - now)),
                          familiar_retained=len(practice & previous & now))
        if not protected - passed:
            protected.update(passed)
        old, previous = passed, now


def training(root, bank):
    from .depth_receipt import report
    from sss_integration.ascii_t3_lookup import INITIAL

    cases = validation(bank)
    out = []
    for seed in SEEDS:
        for record in report(root, seed, 16, arms=((3, 1), (3, 3)), nested=True):
            k = record["depth"]["backward"]
            require(record["initial"] == INITIAL[seed], "Wrong initialization")
            reconcile(root / str(seed) / f"t3k{k}", record["rounds"], cases)
            out.append(record)
    return out


def reduce_probe(data, run, split):
    k = run["depth"]["backward"]
    require((data["seed"], data["k"], data["split"]) == (run["seed"], k, split)
            and data["device"] == ("cpu" if split == "validation" else "cuda")
            and data["checkpoint"] == run["checkpoint"]
            and data["candidate"] == run["rounds"][-1]["candidate"]
            and set(data["results"]) == {"plain", "declared"}, "Wrong endpoint")
    n = 6 if split == "validation" else 18
    masks = {}
    for name, block in data["results"].items():
        panel = lookup_panel(split, name == "declared")
        require(block["panel"] == digest([list(t) for t, _ in panel])
                and len(block["passes"]) == 3, "Wrong panel")
        for depth, row in enumerate(block["passes"], 1):
            mask = row.pop("mask")
            require(len(mask) == row["count"] == n and set(mask) <= {0, 1}
                    and sum(mask) == row["groups"] <= row["correct"] <= row["first"] <= n
                    and set(row["edits"]) == set(CASES[1:]), "Incomplete probe")
            masks[name, depth] = mask
            for key, edit in row["edits"].items():
                limit = edit["flips"] if key in ("key", "needed") else n-edit["flips"]
                require(row["groups"] <= edit["both"] <= min(row["correct"], edit["correct"], limit),
                        "Impossible contrast")
    return masks


def paired(differences):
    require(len(differences) == 3 and all(len(v) == 18 for v in differences), "Incomplete block")
    effects = list(map(mean, zip(*differences, strict=True)))
    rng = Random(5210)
    draws = sorted(mean(rng.choices(effects, k=18)) for _ in range(2000))
    return dict(counts=list(map(sum, differences)), effect=mean(effects),
                interval=[draws[49], draws[1949]])


def main():
    p = argparse.ArgumentParser()
    for arg in ("root", "bank", "out"):
        p.add_argument(arg, type=Path)
    args = p.parse_args()
    runs = training(args.root, args.bank)
    validation_run = read(args.root / "validation-t3.json")
    reduce_probe(validation_run, runs[1], "validation")
    raw, panels = {}, []
    for run in runs:
        s, k = run["seed"], run["depth"]["backward"]
        data = read(args.root / f"t3-{s}-{k}.json")
        raw[s, k] = reduce_probe(data, run, "heldout")
        panels.append(data)
    effects = {}
    for condition in ("plain", "declared"):
        effects[condition] = paired([[a-b for a, b in zip(raw[s, 3][condition, 3],
                                                          raw[s, 1][condition, 3], strict=True)]
                                     for s in SEEDS])
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(validation=validation_run, heldout=panels, effects=effects),
                  out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for run in runs:
            out.write(json.dumps(run, separators=(",", ":"), allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
