"""Matched balanced training from initialization, with independent plateau checks."""

import argparse
import json
from pathlib import Path
from statistics import mean

from .curves import export
from .plateau import study
from .results_matrix import match, write
from .stability import report, validation


def verify_modes(roots, limit):
    if "bf16" not in roots or len(roots) < 2 or limit < 32:
        raise ValueError("Need a reference with complete stability windows")
    ref = study(roots["bf16"], limit)
    initial = {}
    result = {}
    for mode, root in roots.items():
        d = ref if mode == "bf16" else study(root, limit)
        if d["initial"] != ref["initial"]:
            raise ValueError("Initialization changed")
        for seed, (a, b) in enumerate(
            zip(ref["observations"], d["observations"], strict=True), 4201
        ):
            match(a, b)
            meta = json.loads((root / str(seed) / "baseline.json").read_bytes())
            if mode == "bf16":
                if "from_start" in meta:
                    raise ValueError("Expected full-weight control")
                continue
            base = meta["from_start"]
            if base["mode"] != mode or "start_rate" in meta:
                raise ValueError("Unexpected mode or starting rate")
            key = (seed, mode.split("-")[0])
            if (
                initial.setdefault(key, base["packed_initial"])
                != base["packed_initial"]
            ):
                raise ValueError("Packed initialization changed")
        result[mode] = d
    return result


def summarize(bank, roots, limit, out):
    trials = verify_modes(roots, limit)
    panels = validation(bank)
    totals = []
    skills = []
    out.mkdir(parents=True, exist_ok=True)
    for mode, doc in trials.items():
        export(doc, out / mode)
        for seed, series in enumerate(doc["observations"], 4201):
            scores = report(roots[mode] / str(seed), panels, limit)["scores"]
            for name, v in scores.items():
                skills.append(dict(mode=mode, seed=seed, skill=name, **v))
            window = series[-8:]
            totals.append(
                dict(
                    mode=mode,
                    seed=seed,
                    round=limit,
                    tokens=series[-1]["tokens"],
                    seconds=series[-1]["seconds"],
                    final=series[-1]["exact"],
                    stable16=scores["overall"]["always"],
                    peak_MiB=max(r["peak"] for r in series) / 2**20,
                    **{
                        k + "_mean8": mean(r[k] for r in window)
                        if all(k in r for r in window)
                        else ""
                        for k in (
                            "exact",
                            "fresh",
                            "familiar",
                            "train_loss",
                            "validation_loss",
                            "fresh_loss",
                            "lost",
                            "retained",
                        )
                    },
                )
            )
    write(out / "summary.csv", totals)
    write(out / "stability.csv", skills)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("uniform", type=Path)
    p.add_argument("packed", type=Path)
    p.add_argument("limit", type=int)
    p.add_argument("out", type=Path)
    p.add_argument("modes", nargs="+")
    args = p.parse_args()
    if len(set(args.modes)) != len(args.modes) or any(
        "/" in m or not m.startswith("q") for m in args.modes
    ):
        p.error("Use distinct packed mode names")
    summarize(
        args.bank,
        {"bf16": args.uniform, **{m: args.packed / m for m in args.modes}},
        args.limit,
        args.out,
    )
