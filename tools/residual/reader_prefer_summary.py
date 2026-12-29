"""Export or reproduce PREFER tables from all 18 verified frozen states."""

import argparse
from itertools import product
import json
from math import isfinite

from sss.suites.ascii_school.reader_key_rank import require
from .reader_key_verify import fields
from .reader_prefer_tables import ARMS, SEEDS, SIZES, SPLITS, STEPS, tables
from .reader_rehearse_timeline import ROOT, START, load
from .reader_relabel_tables import unique
from .reader_substeps_lag_loss import csv_bytes

PHASES = ("setup", "restore", *(p+"_"+k for p, k in
          product(SPLITS, ("setup", "direct", "global", "score"))), "integrity")
TOTALS = dict(SIZES, cost=18)


def timing(r):
    t = r["timing"]
    fields(t, PHASES)
    values = [t[k] for k in PHASES]
    require(all(type(x) in (int, float) and isfinite(x) and x >= 0 for x in (*values, r["elapsed"]))
            and 0 < sum(values) <= r["elapsed"]+1e-6
            and type(r["peak"]) is int and r["peak"] > 0, "Bad state cost")
    return dict(seed=r["seed"], arm=r["arm"], step=r["step"],
                **{k: t[k] for k in PHASES},
                direct_seconds=sum(t[p+"_direct"] for p in SPLITS),
                global_seconds=sum(t[p+"_global"] for p in SPLITS),
                score_seconds=sum(t[p+"_score"] for p in SPLITS),
                elapsed=r["elapsed"], peak_bytes=r["peak"])


def summarize(reports):
    """Map the output of the independent state verifier onto the paired design."""
    fields(reports, SEEDS)
    costs = []
    cells = {}
    for s in SEEDS:
        report = reports[s]
        require(type(report["seed"]) is int and report["seed"] == s, "Mislabeled seed")
        fields(report["arms"], ARMS)
        for arm in ARMS:
            pair = report["arms"][arm]
            require(type(pair) is list and len(pair) == len(STEPS), "Missing snapshot")
            for r, step in zip(pair, STEPS, strict=True):
                require(all(type(r[k]) is int for k in ("seed", "step", "offset")) and
                        (r["seed"], r["arm"], r["step"], r["offset"]) == (s, arm, step, step-START),
                        "Mislabeled snapshot")
                fields(r["scores"], SPLITS)
                costs.append(timing(r))
                for p in SPLITS:
                    cells[s, arm, p, step] = r["scores"][p]
    return dict(tables(cells), cost=costs)


def study(root=ROOT):
    from .reader_prefer_verify import verify

    references = load(root)
    reports = {}
    for seed in SEEDS:
        raw = json.loads((root/f"prefer-{seed}.json").read_bytes(), object_pairs_hook=unique)
        reports[seed] = verify(raw, references[seed])
    return summarize(reports)


def emit(out, write, root=ROOT):
    require({k: len(v) for k, v in out.items()} == TOTALS, "Incomplete export")
    files = {root/f"prefer-{k}.csv": csv_bytes(rows) for k, rows in out.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in files), "Existing output")
    for path, raw in files.items():
        if write:
            with path.open("xb") as f:
                f.write(raw)
        require(not path.is_symlink() and path.read_bytes() == raw, f"Different {path.name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    emit(study(), args.write)
    for name, n in TOTALS.items():
        print(name, n)
