"""Parameter accounting for the tied ASCII reference model."""

import argparse
import csv
import json
from pathlib import Path


def parameters(shape):
    layers, width, hidden, experts, selected, heads, groups = shape
    if (
        any(type(v) != int or v < 1 for v in shape)
        or selected > experts
        or width % (2 * heads)
        or heads % groups
    ):
        raise ValueError("Invalid reference shape")
    head = width // heads
    # Tied 128-symbol embedding and one final RMSNorm, then per-layer shared tensors.
    shared = 129 * width + layers * (
        2 * width * width + 2 * width * head * groups + 2 * width
    )
    if experts > 1:
        shared += layers * width * experts
    unit = layers * 3 * width * hidden
    return dict(
        parameters=shared + unit * experts,
        active_parameters=shared + unit * selected,
        shared_parameters=shared if experts > 1 else shared + unit,
    )


def pilot_rows(root):
    for experiment in ("practice", "shapes"):
        for run in json.loads((root / (experiment + ".json")).read_bytes()):
            spec = run["spec"]
            counts = parameters(spec["shape"])
            if counts["parameters"] != run["parameters"]:
                raise ValueError("Parameter count differs from host")
            elapsed = tokens = 0
            for i, row in enumerate(run["rounds"], 1):
                tokens += row["training_tokens"]
                elapsed += row["train_seconds"]
                if row["round"] != i:
                    raise ValueError("Unexpected round order")
                yield dict(
                    experiment=experiment,
                    profile=spec["profile"],
                    budget=spec["budget"],
                    seed=spec["seed"],
                    **counts,
                    round=i,
                    tokens=tokens,
                    seconds=elapsed,
                    exact=row["exact"],
                    total=run["validation_cases"],
                    training_tps=tokens / elapsed,
                    peak_bytes=row["peak_bytes"],
                )
            if tokens != run["training_tokens"]:
                raise ValueError("Token mismatch")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rows = list(pilot_rows(args.root))
    with args.output.open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
