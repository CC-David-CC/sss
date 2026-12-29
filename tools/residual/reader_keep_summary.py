"""Check and export the paired KEEP comparisons from verified public aggregates."""

import argparse
from itertools import product
import json

from sss.suites.ascii_school.reader_key_rank import require
from .reader_keep_effects import AFTER, CUT, N, SEEDS, SPLITS
from .reader_keep_tables import SIZES, references, tables
from .reader_prevention_timeline import index
from .reader_rehearse_fit import familiar
from .reader_rehearse_timeline import ARMS, HISTORIES, METRICS, ROOT, START, load, scores
from .reader_relabel_tables import unique
from .reader_substeps_lag_loss import csv_bytes

BRANCHES = {"off": "discard", "on": "keep"}
TOTALS = dict(SIZES, readings=324)


def read_arms(report, matched):
    seed = report["seed"]
    require(report["arms"].keys() == set(ARMS), "Missing continuation")
    for arm, panel, (branch, side) in product(ARMS, SPLITS, BRANCHES.items()):
        rows = report["arms"][arm][branch]["rows"]
        require(len(rows) == len(AFTER), "Unfinished continuation")
        for t, r in zip(AFTER, rows, strict=True):
            require((r["offset"], r["step"]) == (CUT+t, START+CUT+t), "Wrong clock")
            v = scores(r, panel)
            require(all(matched[seed, arm, panel, m, t][side] == v[m] for m in METRICS),
                    "Scores disagree with paired membership")
            x, y, both = v["b_returned"], v["true_a"], v["path"]
            require(max(0, x+y-N) <= both <= min(x, y), "Unmatched two-call answers")
            assisted = r["assisted"]
            require(set(assisted) == (set(SPLITS) if t in (0, AFTER[-1]) else set()),
                    "Wrong assistance time")
            caller = assisted[panel]["to_ab"] if assisted else {}
            if assisted:
                require(all(type(caller.get(k)) is int for k in ("exact", "strict"))
                        and 0 <= caller["strict"] <= caller["exact"] <= N, "Missing assisted reading")
            yield dict(seed=seed, arm=arm, panel=panel, branch=branch, elapsed=t, step=r["step"],
                       n=N, practice=familiar(r["fit"]), familiar=familiar(v),
                       b_only_failed=y-both, a_only_failed=x-both,
                       both_failed=N-x-y+both, renamed=caller.get("exact"),
                       renamed_strict=caller.get("strict"), **{k: v[k] for k in METRICS})


def summarize(prior, reports):
    out = tables(prior, references(reports))
    keys = "seed arm panel metric elapsed"
    matched = index(out["progress"], keys, product(SEEDS, ARMS, SPLITS, HISTORIES, AFTER))
    out["readings"] = [row for s in SEEDS for row in read_arms(reports[s], matched)]
    require({k: len(v) for k, v in out.items()} == TOTALS, "Incomplete summary")
    return out


def study(root=ROOT):
    from .reader_keep import verify
    prior = load(root)
    reports = {}
    for seed in SEEDS:
        raw = json.loads((root/f"keep-{seed}.json").read_bytes(), object_pairs_hook=unique)
        require(raw["seed"] == seed, "Wrong reader")
        reports[seed] = verify(raw, prior[seed])
    return summarize(prior, reports)


def emit(out, write, root=ROOT):
    require({k: len(rows) for k, rows in out.items()} == TOTALS, "Incomplete export")
    files = {root/f"keep-{k}.csv": csv_bytes(rows) for k, rows in out.items()}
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
