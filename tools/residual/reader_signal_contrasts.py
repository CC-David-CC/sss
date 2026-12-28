"""Summarize five verified, matched forks. All effects are in counts per 96 starts."""

import argparse
from itertools import product
import json

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import (
    FAMILIAR, METRICS, NATIVE, OFFSETS, OVERLAPS, SIGNALS, SPLITS, START, contrasts,
)
from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_substeps_lag_loss import csv_bytes
from .reader_switch_early import N, ROOT
from .reader_switch_timeline import partition


COMPARISONS = (
    "both_minus_native", "both_minus_shift", "both_minus_trace",
    "trace_minus_answer", "native_minus_answer", "interaction", "answer_minus_initial",
)
EXPECTED = dict(series=150, native=450, pairs=2100, effects=210, signs=245, batches=60)


def delta(values, initial):
    """A shifted fork still gets the trace. Do not include it in the interaction."""
    require(set(values) == set(SIGNALS)
            and all(type(x) is int and 0 <= x <= N for x in (*values.values(), initial)),
            "Invalid signal counts")
    a, t, r, b, s = (values[k] for k in ("answer", "trace", "native", "both", "shift"))
    return dict(both_minus_native=b-r, both_minus_shift=b-s, both_minus_trace=b-t,
                trace_minus_answer=t-a, native_minus_answer=r-a, interaction=(b-r)-(t-a),
                answer_minus_initial=a-initial)


def direction(values):
    """Both panels per seed must agree strictly. A zero prevents a common sign."""
    require(len(values) == len(SEEDS)*len(SPLITS) and all(type(v) is int for v in values),
            "Missing panel or seed")
    return dict(up=sum(x > 0 for x in values), down=sum(x < 0 for x in values),
                ties=values.count(0), low=min(values), high=max(values),
                common=int(min(values) > 0)-int(max(values) < 0))


def components(panel, native):
    """Keep the true-key control and the conditional final call distinct."""
    b = panel["operations"]["B"]["self"]
    full, keys = b["full"], b["keys"]
    a = panel["operations"]["A"]["value"]
    modes = panel["programs"]["BA"]["arms"]
    r = modes["self_full"]
    x, y = full["exact"], a["exact"]
    require(b["n"] == r["n"] == N and r["first"] == x
            and max(0, x+y-N) <= r["both"] <= min(x, y)
            and r["both"]+r["final_only"] == r["exact"]
            and r["exact"] <= r["stop"] <= r["valid"] <= min(full["in_range"], full["stop"])
            and modes["true"]["both"] == y and r["path_strict"] <= r["both"],
            "Incompatible B or A path")
    bins = partition(b)
    require(all(native[k]["n"] == N for k in FAMILIAR), "Incomplete native panel")
    return dict(b_row=b["row"], b_legal=full["in_range"], b_correct=full["correct"],
                b_stop=full["stop"], b_accepted=r["valid"], b_returned=x, b_ranked=keys["correct"],
                b_restricted=keys["exact"], a_stop=a["stop"], true_a=y, final_stop=r["stop"],
                final=r["exact"], final_only=r["final_only"], path=r["both"], strict=r["path_strict"],
                **{arm+"_path": modes[arm]["both"] for arm in ("self_keys", "toggled", "value", "swap")},
                **{k: native[k]["exact"] for k in FAMILIAR},
                **{"b_"+k: v for k, v in bins.items() if k != "returned"})


def match(row, first, second):
    """The identifier order in the raw pairs is the reference followed by the new fork."""
    kept, lost, gained = (row[k] for k in ("kept", "lost", "gained"))
    neither = N-kept-lost-gained
    require(all(type(v) is int and 0 <= v <= N for v in (first, second, kept, lost, gained, neither))
            and first == kept+lost and second == kept+gained, "Invalid matched starts")
    return dict(start=first, end=second, kept=kept, lost=lost, gained=gained, neither=neither,
                net=second-first, changed=lost+gained)


def readings(data):
    series, familiar = [], []
    for seed in SEEDS:
        require(data[seed]["seed"] == seed and set(data[seed]["arms"]) == set(SIGNALS), "Wrong fork")
        for arm in SIGNALS:
            rows = data[seed]["arms"][arm]["rows"]
            require([r["offset"] for r in rows] == list(OFFSETS), "Missing reading")
            for r, panel in product(rows, SPLITS):
                require(r["step"] == START+r["offset"], "Wrong clock")
                index = dict(seed=seed, panel=panel, arm=arm, offset=r["offset"], step=r["step"])
                native = r["native"][panel]
                out = components(r["scores"][panel], native)
                series.append(dict(**index, n=N, **out))
                for op in FAMILIAR:
                    familiar.append(dict(**index, program=op, **{k: native[op][k] for k in NATIVE}))
    return series, familiar


def paired_rows(reports, grid):
    fields = ("before", "after", "panel", "offset", "metric")
    for seed in SEEDS:
        rows = reports[seed]["pairs"]
        pairs = {tuple(r[k] for k in fields): r for r in rows}
        require(len(rows) == len(pairs) == sum(1 for _ in contrasts()), "Incomplete matched grid")
        for key in contrasts():
            label = tuple(key[k] for k in fields)
            require(label in pairs, "Wrong matched coordinates")
            before, after, panel, offset, metric = label
            a, b = (grid[seed, panel, arm, offset][metric] for arm in (before, after))
            counts = match(pairs[label], a, b)
            require(offset != 0 or counts["changed"] == 0, "Initial starts differ")
            yield dict(seed=seed, **key, n=N, **counts)


def batches(data):
    """Cumulative exposure and clipping, never counting an accidental match as missing."""
    for seed, arm in product(SEEDS, SIGNALS):
        updates = data[seed]["arms"][arm]["updates"]
        require(len(updates) == OFFSETS[-1], "Incomplete updates")
        for limit in OFFSETS[1:]:
            rows = updates[:limit]
            counts = {}
            for key in OVERLAPS:
                values = [8*r[key] for r in rows]
                require(all(0 <= v <= 8 and int(v) == v for v in values), "Invalid coincidence")
                counts[key] = int(sum(values))
            norms = [r["norm"] for r in rows]
            scale = [r["scale"] for r in rows]
            require(all(0 < x <= 1 for x in scale), "Invalid clip factor")
            yield dict(seed=seed, arm=arm, offset=limit, examples=8*limit, **counts,
                       clipped=sum(x < 1 for x in scale), mean_scale=sum(scale)/limit,
                       min_scale=min(scale), mean_norm=sum(norms)/limit, max_norm=max(norms))


def tables(reports):
    require(set(reports) == set(SEEDS), "Need all seeds")
    series, native = readings(reports)
    grid = {(r["seed"], r["panel"], r["arm"], r["offset"]): r for r in series}
    pairs = list(paired_rows(reports, grid))
    effects = []
    for offset, metric, seed, panel in product(OFFSETS, METRICS, SEEDS, SPLITS):
        initial = grid[seed, panel, "answer", 0][metric]
        cells = {arm: grid[seed, panel, arm, offset][metric] for arm in SIGNALS}
        effects.append(dict(offset=offset, metric=metric, seed=seed, panel=panel, n=N,
                            initial=initial, **cells, **delta(cells, initial)))
    signs = []
    for offset, metric, contrast in product(OFFSETS, METRICS, COMPARISONS):
        values = [r[contrast] for r in effects if r["offset"] == offset and r["metric"] == metric]
        signs.append(dict(offset=offset, metric=metric, contrast=contrast, **direction(values)))
    out = dict(series=series, native=native, pairs=pairs, effects=effects, signs=signs, batches=list(batches(reports)))
    require({k: len(v) for k, v in out.items()} == EXPECTED, "Incomplete signal study")
    return out


def study(root=ROOT):
    from .reader_signal import verify

    return tables({seed: verify(json.loads((root/f"signal-{seed}.json").read_bytes()), root=root)
                   for seed in SEEDS})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create new CSV files. By default verify existing bytes.")
    args = parser.parse_args()
    output = {ROOT/f"signal-{k}.csv": csv_bytes(rows) for k, rows in study().items()}
    if args.write:
        require(not any(path.exists() for path in output), "One or more tables already exist")
    for path, blob in output.items():
        if args.write:
            with path.open("xb") as dest:
                dest.write(blob)
        require(path.read_bytes() == blob, "Different "+path.name)
        print(path.name, blob.count(b"\n")-1)
