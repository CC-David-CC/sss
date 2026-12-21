"""Verify a fixed-mean learning-rate comparison and its batch exposures."""

import argparse
import json
from pathlib import Path
from .interventions import (
    ALL_BATCHES,
    ALTERNATING,
    PAIRED_BATCH,
    batch_order,
    multiplier,
)
from .results_matrix import write
from .update_report import compare


def validate_plan(mode, r, receipt, base):
    if mode not in ALL_BATCHES or r <= 256:
        raise ValueError("Expected a paired-batch continuation")
    if any(
        receipt[k] != base[k]
        for k in ("tokens", "labels", "selection", "steps", "examples")
    ):
        raise ValueError("Different exposure")
    steps = receipt["batch_plan"]
    if (
        receipt["steps"] != 64
        or [step["examples"] for step in steps] != list(batch_order(mode)) * 32
        or receipt["examples"] != 2048
    ):
        raise ValueError("Unexpected batch schedule")
    if (
        any(s["labels"] <= 0 for s in steps)
        or sum(s["labels"] for s in steps) != base["labels"]
    ):
        raise ValueError("Label count mismatch")
    if any(
        s["lr"] != 0.00055 * multiplier(mode, (r - 1) * 64 + i)
        for i, s in enumerate(steps, 1)
    ):
        raise ValueError("Rate schedule mismatch")


def cycles(root, bank, seeds, partial, both_orders=False):
    batches = ALL_BATCHES if both_orders else PAIRED_BATCH
    for seed in seeds:
        modes = ["constant", "eighth"]
        for mode in (*ALTERNATING, *batches):
            if (
                partial
                and not (root / mode / str(seed) / "r000272/assessment.json").is_file()
            ):
                continue
            modes.append(mode)
        if len(modes) == 2:
            continue
        doc = compare(root, bank, seed, modes, 272)
        control = doc["modes"]["eighth"]
        for mode in modes[1:]:
            item = doc["modes"][mode]
            if mode in batches:
                for r in range(257, 273):

                    def read(name):
                        return json.loads(
                            (
                                root / name / str(seed) / f"r{r:06d}/training.json"
                            ).read_bytes()
                        )

                    validate_plan(mode, r, read(mode), read("eighth"))
            scores = item["scores"]["overall"]
            yield dict(
                seed=seed,
                mode=mode,
                final=scores["last"],
                always=scores["always"],
                **item["mean16"],
                delta_final=scores["last"] - control["scores"]["overall"]["last"],
                delta_fresh=item["mean16"]["fresh"] - control["mean16"]["fresh"],
                delta_exact=item["mean16"]["exact"] - control["mean16"]["exact"],
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("bank", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--partial", action="store_true")
    p.add_argument("--both-orders", action="store_true")
    args = p.parse_args()
    data = list(
        cycles(args.root, args.bank, (4201, 4202, 4203), args.partial, args.both_orders)
    )
    if not data:
        raise ValueError("No matched results")
    write(args.output, data)
