"""Bind the T=3 K=2 follow-up to the fixed K=1 and K=3 observations."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.levels import validation
from sss.suites.ascii_school.residual_report import require
from .audit_t3_lookup import audit, check_probe
from .t3_receipt import SEEDS, paired, read, reconcile, reduce_probe


def prefix(root, seed, reference, end):
    """Check completed observation files only. Never open a changing checkpoint."""
    directory = root / str(seed) / "t3k2"
    baseline = read(directory / "baseline.json")
    require((seed, baseline["initial"]) == (reference["seed"], reference["initial"])
            and baseline["depth_screen"] == dict(reference["depth"], backward=2),
            "Wrong model or treatment")
    outcomes = []
    for i in range(1, end+1):
        folder = directory / f"r{i:06d}"
        assessment = read(folder / "assessment.json")
        training = read(folder / "training.json")
        row = assessment["row"]
        ref = reference["rounds"][i-1]
        key = digest([baseline["initial"], training["selection"], sorted(assessment["fresh"]),
                      sorted(assessment["familiar"]), row["tokens"]])
        require(key == ref["paired"] and digest(assessment["selection"]) == training["selection"]
                and row["tokens"] == ref["tokens"] and row["round"] == ref["round"] == i
                and not row["qualified"], "Unmatched training or evaluation")
        outcomes.append([row[k] for k in ("exact", "retained", "gained", "lost", "fresh", "familiar")])
    return outcomes


def matches(run, reference):
    require(run["seed"] == reference["seed"] and run["initial"] == reference["initial"]
            and run["depth"] == dict(reference["depth"], backward=2)
            and len(run["rounds"]) == len(reference["rounds"]) == 16, "Wrong run")
    for row, ref in zip(run["rounds"], reference["rounds"], strict=True):
        require(all(row[k] == ref[k] for k in ("round", "paired", "tokens", "qualified")),
                "Wrong training order or budget")
        require(row["skills"].keys() == ref["skills"].keys(), "Changed skills")
        for name in ref["skills"]:
            a, b = row["skills"][name], ref["skills"][name]
            require((a["frozen"], a["total"]) == (b["frozen"], b["total"]), "Different denominator")


def export(root, bank, out):
    from .depth_receipt import report
    anchors, prior = audit()
    cases = validation(bank)
    middle = []
    masks = {}
    for i, seed in enumerate(SEEDS):
        prefix(root, seed, anchors[2*i], 16)
        run, = report(root, seed, 16, arms=((3, 2),), nested=True)
        reconcile(root / str(seed) / "t3k2", run["rounds"], cases)
        probe = read(root / f"t3-{seed}-2.json")
        masks[seed, 2] = reduce_probe(probe, run, "heldout")
        check_probe(probe, run, "heldout")
        for j, k in enumerate((1, 3), 2*i):
            matches(run, anchors[j])
            original = read(root / f"t3-{seed}-{k}.json")
            masks[seed, k] = reduce_probe(original, anchors[j], "heldout")
            require(original == prior["heldout"][j], "Original probe changed")
        middle.append(dict(run=run, probe=probe))
    effects = {}
    for name in ("plain", "declared"):
        for k in (1, 3):
            effects[f"{name}-k2-k{k}"] = paired([
                [x-y for x, y in zip(masks[s, 2][name, 3], masks[s, k][name, 3], strict=True)]
                for s in SEEDS])
    with out.open("x") as f:
        json.dump(dict(middle=middle, effects=effects), f, allow_nan=False, separators=(",", ":"))
        f.write("\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--through", type=int, choices=range(1, 17))
    p.add_argument("--out", type=Path)
    p.add_argument("--bank", type=Path)
    args = p.parse_args()
    if args.through and not (args.out or args.bank):
        runs, _ = audit()
        for s, r in zip(SEEDS, runs[::2], strict=True):
            print(s, prefix(args.root, s, r, args.through)[-1])
    elif args.bank and args.out and not args.through:
        export(args.root, args.bank, args.out)
    else:
        p.error("Use --through for a completed prefix or --out and --bank for final export")


if __name__ == "__main__":
    main()
