"""Separate motion without new gradients from the cost of taking answer steps."""

import argparse
import json
from itertools import product
from math import isclose, isfinite

from sss.suites.ascii_school.reader_coast import (
    ARMS, METRICS, OFFSETS, PARAMETERS, SPLITS, START, contrasts, optimizer_step,
)
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_signal_contrasts import FAMILIAR, N, NATIVE, ROOT, components, direction, match
from .reader_substeps_lag_loss import csv_bytes


# Display as first minus second. Pair membership is stored in schedule order.
QUESTIONS = (
    ("coast", "decay"), ("decay", "frozen"), ("coast", "frozen"), ("answer", "coast"),
    ("no_first", "answer"), ("reset", "answer"), ("reset", "no_first"),
)
SIZES = dict(series=180, native=540, pairs=3150, effects=1470, signs=245, motion=90)


def recorded(a, b):
    """Return the ordered source pair and whether the displayed change needs reversing."""
    require(a != b and a in ARMS and b in ARMS, "Expected two different forks")
    return (a, b, True) if ARMS.index(a) < ARMS.index(b) else (b, a, False)


def effect(pair, reverse):
    """Make gained minus lost equal to the signed difference, even across ties."""
    start, end = pair["start"], pair["end"]
    gained, lost = pair["gained"], pair["lost"]
    if reverse:
        start, end, gained, lost = end, start, lost, gained
    require(gained-lost == end-start, "Sign error")
    return dict(reference=start, result=end, net=end-start, kept=pair["kept"], lost=lost,
                gained=gained, neither=pair["neither"])


def motion(seed, arm, part, norm):
    require(isfinite(norm) and norm > 0 and part["active_count"] == PARAMETERS,
            "Bad parent norm or active set")
    require([r["offset"] for r in part["rows"]] == list(OFFSETS)
            and len(part["updates"]) == OFFSETS[-1], "Wrong timeline")
    for point in part["rows"]:
        t = point["offset"]
        length, fraction = point["displacement"], point["relative"]
        require(isfinite(length) and length >= 0 and isclose(fraction, length/norm, rel_tol=1.e-10)
                and ((t != 0 and arm != "frozen") or length == 0), "Wrong displacement")
        require(point["step"] == START+t and point["opt_step"] == optimizer_step(arm, t),
                "Wrong exposure or optimizer clock")
        used = t if arm in ("answer", "no_first", "reset") else 0
        steps = 0 if arm == "frozen" else t
        yield dict(seed=seed, arm=arm, offset=t, step=point["step"], opt_step=point["opt_step"],
                   backward=t, steps=steps, current_gradients_used=used, explicit_zero_steps=steps-used,
                   active=part["active_count"], parent_norm=norm, displacement=length, relative=fraction)


def readings(data):
    series, native, moves = [], [], []
    for seed, arm in product(SEEDS, ARMS):
        report = data[seed]
        require(report["seed"] == seed and set(report["arms"]) == set(ARMS), "Wrong reader")
        part = report["arms"][arm]
        moves.extend(motion(seed, arm, part, report["parent_norm"]))
        for row, panel in product(part["rows"], SPLITS):
            index = dict(seed=seed, panel=panel, arm=arm, offset=row["offset"],
                         step=row["step"], opt_step=row["opt_step"])
            known = row["native"][panel]
            series.append(dict(**index, n=N, **components(row["scores"][panel], known)))
            for name in FAMILIAR:
                native.append(dict(**index, program=name, **{k: known[name][k] for k in NATIVE}))
    return series, native, moves


def paired(reports, grid):
    for seed in SEEDS:
        for xyz, counts in zip(contrasts(), reports[seed]["pairs"], strict=True):
            require(all(counts[k] == v for k, v in xyz.items()), "Wrong pair coordinates")
            def value(name):
                return grid[seed, xyz["panel"], name, xyz["offset"]][xyz["metric"]]
            observations = match(counts, value(xyz["before"]), value(xyz["after"]))
            require(xyz["offset"] or not observations["changed"], "Unmatched initial starts")
            yield dict(seed=seed, **xyz, n=N, **observations)


def differences(pairs):
    lookup = {(r["seed"], r["panel"], r["offset"], r["metric"], r["before"], r["after"]): r
              for r in pairs}
    require(len(lookup) == len(pairs) == SIZES["pairs"], "Incomplete comparisons")
    effects, signs = [], []
    for t, metric, (a, b) in product(OFFSETS, METRICS, QUESTIONS):
        before, after, reverse = recorded(a, b)
        index = dict(offset=t, metric=metric, contrast=a+"_minus_"+b)
        values = []
        for s, p in product(SEEDS, SPLITS):
            pair = lookup[s, p, t, metric, before, after]
            change = effect(pair, reverse)
            effects.append(dict(**index, seed=s, panel=p, n=N, **change))
            values.append(change["net"])
        signs.append(dict(**index, **direction(values)))
    return effects, signs


def tables(reports):
    require(set(reports) == set(SEEDS), "Need all matched readers")
    series, native, moves = readings(reports)
    grid = {(r["seed"], r["panel"], r["arm"], r["offset"]): r for r in series}
    for seed, panel, t in product(SEEDS, SPLITS, OFFSETS):
        start, end = (grid[seed, panel, "frozen", j] for j in (0, t))
        require(all(start[k] == end[k] for k in METRICS), "Frozen performance changed")
    pairs = list(paired(reports, grid))
    effects, signs = differences(pairs)
    result = dict(series=series, native=native, pairs=pairs, effects=effects, signs=signs, motion=moves)
    require({k: len(v) for k, v in result.items()} == SIZES, "Wrong output size")
    return result


def study(root=ROOT):
    from .reader_coast import verify

    return tables({s: verify(json.loads((root/f"coast-{s}.json").read_bytes()), root=root) for s in SEEDS})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create new tables. Default verifies published bytes.")
    args = parser.parse_args()
    output = {ROOT/f"coast-{key}.csv": csv_bytes(rows) for key, rows in study().items()}
    if args.write:
        require(not any(path.exists() for path in output), "Existing table")
    for path, blob in output.items():
        if args.write:
            with path.open("xb") as dest:
                dest.write(blob)
        require(path.read_bytes() == blob, "Different "+path.name)
        print(path.name, blob.count(b"\n")-1)
