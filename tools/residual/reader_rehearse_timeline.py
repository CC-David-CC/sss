"""Follow the same starts across the full REHEARSE schedule and after the last reminder."""

import argparse
from itertools import combinations, product
import json

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import SEEDS
from sss.suites.ascii_school.reader_sustain import ARMS, JOINT, METRICS, SPLITS, START
from .reader_coast_contrasts import effect
from .reader_prevention_timeline import index
from .reader_rehearse_fit import FAMILIAR, GRID, MILESTONES, STRICT, diagnose, familiar, shared
from .reader_signal_contrasts import N, ROOT, direction, match
from .reader_substeps_lag_loss import csv_bytes
from .reader_sustain_timeline import COMMON, CONTRASTS, HISTORIES, nested, scores

CUT, END = 24576, 27648
TIMES = (0, 8, 16, 128, 512, 1536, 2944, 3072, 6144, 9216, 12288, 15360, 18432, 21504, 24448,
         CUT, 24577, 24584, 24592, 24608, 24704, 25088, 26112, END)
ANCHORS = (0, CUT)
INTERFACES = (("external", "path", "strict"), ("native", "BA", "BA_strict"))
SIZES = dict(series=432, practice=216, fit=9, joint=864, history=8316, milestones=252,
             effects=5184, signs=864, gates=8, late=36)


def trajectory(counts, anchor):
    """Count every return, the first observed pass and the first break since an anchor."""
    require(type(anchor) is int and anchor in ANCHORS, "Unknown reference")
    baseline = shared(counts, TIMES, [anchor])
    start = TIMES.index(anchor)
    mult = [(m >> start, n) for m, n in counts]
    previous = baseline
    continuous = baseline
    unseen = N-baseline
    for i, t in enumerate(TIMES[start:]):
        bit = 1 << i
        prefix = bit*2-1
        now = then_and_now = first_pass = protected = retained = 0
        for m, n in mult:
            if not m & bit:
                continue
            now += n
            retained += n if m & 1 else 0
            protected += n if m & prefix == prefix else 0
            then_and_now += n if m & (bit >> 1) else 0
            first_pass += n if m & prefix == bit else 0
        if i:
            unseen -= first_pass
        row = dict(anchor=anchor, offset=t, elapsed=t-anchor, n=N, correct=now,
                   protected=protected, returned=retained-protected, acquired=now-retained,
                   missing=N-unseen-now, never=unseen, baseline=baseline,
                   shared=retained, dropped=baseline-retained, kept=then_and_now if i else None,
                   lost=previous-then_and_now if i else None, gained=now-then_and_now if i else None,
                   first_pass=first_pass if i else None, first_loss=continuous-protected if i else None)
        require(0 <= protected <= retained <= min(baseline, now) and now <= N-unseen
                and (not i or first_pass <= row["gained"] and row["first_loss"] <= row["lost"]),
                "Impossible success history")
        yield row
        previous, continuous = now, protected


def collect(report, out):
    """A and B failures are disjoint here. True A is scored even when B failed."""
    seed = report["seed"]
    grid = {}
    for arm in ARMS:
        readings = report["arms"][arm]["rows"]
        require(len(readings) == len(TIMES), "Missing follow-up")
        practice, fresh = {}, {}
        for t, r in zip(TIMES, readings, strict=True):
            require(r["offset"] == t and r["step"] == START+t, "Wrong time")
            ids = dict(seed=seed, arm=arm, offset=t, step=START+t)
            train = familiar(r["fit"])
            tests = {}
            for p in SPLITS:
                v = grid[arm, p, t] = scores(r, p)
                tests[p] = familiar(v)
                x, y, z = v["b_returned"], v["true_a"], v["path"]
                require(max(0, x+y-N) <= z <= min(x, y), "Impossible share of complete paths")
                extra = min(t, CUT)*8
                out["series"].append(dict(ids, panel=p, n=N, composition_examples=t*8, field_evaluated=extra,
                                          field_applied=0 if arm == "sham" else extra,
                                          b_only_failed=y-z, a_only_failed=x-z, both_failed=N-x-y+z, **v))
            out["practice"].append(dict(ids, n=3*N, **{k: r["fit"][k] for k in FAMILIAR},
                                        practice=train, **tests, regular=int(t in GRID)))
            if t in GRID:
                practice[t], fresh[t] = train, tests["fresh"]
        out["fit"].append(dict(seed=seed, arm=arm, **diagnose(practice, fresh)))
    return grid


def coupled(report, out, grid):
    seed = report["seed"]
    keys = [(a, p, t, x, y) for a, p, t, (x, y) in product(ARMS, SPLITS, TIMES, JOINT)]
    pairs = index(report["joint"], "arm panel offset external native", keys)
    for key in keys:
        a, p, t, x, y = key
        v = grid[a, p, t]
        c = match(pairs[key], v[x], v[y])
        v[COMMON[x, y]] = c["kept"]
        out["joint"].append(dict(seed=seed, panel=p, arm=a, offset=t, external=x, native=y, n=N,
                                 external_pass=v[x], native_pass=v[y], both=c["kept"],
                                 external_only=c["lost"], native_only=c["gained"], neither=c["neither"]))

    ordered = tuple(combinations(ARMS, 2))
    pairs = index(report["pairs"], "before after panel offset metric",
                  ((x, y, p, t, m) for (x, y), p, t, m in product(ordered, SPLITS, TIMES, METRICS)))
    for (a, b), p, t, m in product(CONTRASTS, SPLITS, TIMES, METRICS):
        x, y = sorted((a, b), key=ARMS.index)
        pair = match(pairs[x, y, p, t, m], grid[x, p, t][m], grid[y, p, t][m])
        require(t or pair["changed"] == 0, "Different parent starts")
        out["effects"].append(dict(seed=seed, panel=p, offset=t, metric=m, contrast=a+"_minus_"+b,
                                   n=N, **effect(pair, x == a)))


def longitudinal(report, out, grid):
    seed = report["seed"]
    cells = index(report["histories"], "arm panel metric", product(ARMS, SPLITS, METRICS))
    pairs = index(report["cohistories"], "arm panel external native",
                  ((a, p, x, y) for a, p, (x, y) in product(ARMS, SPLITS, JOINT)))
    for (a, p, x, y), v in pairs.items():
        cells[a, p, COMMON[x, y]] = v
    for a, p in product(ARMS, SPLITS):
        key = dict(seed=seed, panel=p, arm=a)
        counts = {m: cells[a, p, m]["counts"] for m in HISTORIES}
        held = {m: shared(c, TIMES, MILESTONES) for m, c in counts.items()}
        nested(held)
        for m, n in held.items():
            left, right = (grid[a, p, t][m] for t in MILESTONES)
            require(max(0, left+right-N) <= n <= min(left, right), "Incorrect milestone overlap")
            out["milestones"].append(dict(key, metric=m, n=N, at_12288=left, at_24576=right,
                                          shared=n, lost=left-n, gained=right-n, neither=N-left-right+n,
                                          at_90=int(n >= STRICT)))
        for h in ANCHORS:
            seq = [trajectory(counts[m], h) for m in HISTORIES]
            for i, entries in enumerate(zip(*seq, strict=True), start=TIMES.index(h)):
                active = dict(zip(HISTORIES, entries, strict=True))
                for m, row in active.items():
                    require(row["correct"] == grid[a, p, TIMES[i]][m], "History disagrees with scores")
                    out["history"].append(dict(key, metric=m, **row))
                for col in ("correct", "protected", "shared", "kept"):
                    if col != "kept" or TIMES[i] != h:
                        nested({m: row[col] for m, row in active.items()})


def decisions(history):
    cells = index(history, "seed panel arm anchor offset metric",
                  ((s, p, a, h, t, m) for s, p, a, h, t, m
                   in product(SEEDS, SPLITS, ARMS, ANCHORS, TIMES, HISTORIES) if t >= h))
    gates, rises = [], []
    for interface, original, strict in INTERFACES:
        for s, p, a in product(SEEDS, SPLITS, ARMS):
            def point(t):
                return cells[s, p, a, 0, t, strict]
            peak = max(point(t)["correct"] for t in TIMES if t <= CUT+128)
            first = point(TIMES[-2])["correct"]
            last = point(END)["correct"]
            kept = point(END)["kept"]
            require(max(0, first+last-N) <= kept <= min(first, last), "Invalid final pair")
            rises.append(dict(seed=s, panel=p, arm=a, interface=interface, early_high=peak,
                              at_26112=first, at_27648=last, shared=kept, margin=kept-peak,
                              passed=int(kept > peak)))
        for arm in ARMS:
            block = [r for r in rises if r["arm"] == arm and r["interface"] == interface]
            for r in block:
                r["all_six"] = int(all(v["passed"] for v in block))
        for t, col in ((CUT, "correct"), (CUT+128, "correct"), (END, "correct"), (END, "protected")):
            margins = {}
            for control, m in product(("sham", "swap"), (original, strict)):
                contrasts = [cells[s, p, "target", CUT, t, m][col]-cells[s, p, control, CUT, t, m][col]
                             for s, p in product(SEEDS, SPLITS)]
                margins[control+("_original" if m == original else "_strict")] = min(contrasts)
            gates.append(dict(interface=interface, offset=t, measure=col, **margins,
                              passed=int(min(margins.values()) > 0)))
        block = [r for r in gates if r["interface"] == interface]
        for r in block:
            r["sustained"] = int(all(v["passed"] for v in block))
    return gates, rises


def tables(reports):
    require(set(reports) == set(SEEDS), "Incomplete seed set")
    out = {name: [] for name in SIZES}
    for seed in SEEDS:
        r = reports[seed]
        require(r["seed"] == seed and set(r["arms"]) == set(ARMS), "Wrong reader or arm")
        grid = collect(r, out)
        coupled(r, out, grid)
        longitudinal(r, out, grid)
    by_key = {}
    for r in out["effects"]:
        by_key.setdefault((r["offset"], r["metric"], r["contrast"]), []).append(r["net"])
    for (t, metric, contrast), values in by_key.items():
        out["signs"].append(dict(offset=t, metric=metric, contrast=contrast, **direction(values)))
    out["gates"], out["late"] = decisions(out["history"])
    require({k: len(v) for k, v in out.items()} == SIZES, "Unexpected table sizes")
    return out


def load(root=ROOT):
    from sss.suites.ascii_school import reader_rehearse as protocol
    from .reader_rehearse import verify
    from .reader_relabel_tables import unique
    require((ARMS, JOINT, METRICS, SPLITS, START, TIMES, CUT)
            == (protocol.ARMS, protocol.JOINT, protocol.METRICS, protocol.SPLITS, protocol.START,
                protocol.OFFSETS, protocol.WITHDRAW), "Changed measurement schedule")
    reports = {}
    for s in SEEDS:
        data = json.loads((root/f"rehearse-{s}.json").read_bytes(), object_pairs_hook=unique)
        require(data["seed"] == s, "Mislabeled reading")
        reports[s] = verify(data, root=root)
    schedules = {tuple(c["offset"] for c in arm["snapshots"])
                 for r in reports.values() for arm in r["arms"].values()}
    require(len(schedules) == 1, "Different checkpoint schedules across readers")
    return reports


def emit(out, write, root=ROOT):
    bodies = {root/f"rehearse-{name}.csv": csv_bytes(rows) for name, rows in out.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in bodies), "Existing output")
    for path, data in bodies.items():
        if write:
            with path.open("xb") as f:
                f.write(data)
        require(path.read_bytes() == data, f"Different {path.name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    emit(tables(load()), args.write)
    for name, size in SIZES.items():
        print(name, size)
