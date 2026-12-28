"""Compare a two-call reader with the same reader answering one combined prompt."""

import argparse
from itertools import combinations, product
import json

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import START
from sss.suites.ascii_school.reader_substeps import SEEDS
from sss.suites.ascii_school.reader_sustain import ARMS, JOINT, METRICS, OFFSETS, SPLITS, WITHDRAW as CUT
from .reader_coast_contrasts import effect
from .reader_prevention_timeline import index
from .reader_signal_contrasts import N, ROOT, components, direction, match
from .reader_substeps_lag_loss import csv_bytes

ANCHORS = (0, CUT)
PROGRAMS = ("AA", "AB", "BA", "BB")
COMMON = {("path", "BA"): "both", ("strict", "BA_strict"): "both_strict"}
HISTORIES = (*METRICS, *COMMON.values())
CONTRASTS = (("target", "sham"), ("swap", "sham"), ("target", "swap"))
SIZES = dict(series=288, joint=576, history=6300, effects=3456, signs=576, gates=8, late=36)


def sparse(counts):
    """A row is a strictly increasing mask and a positive multiplicity. Bit 0 is first."""
    require(type(counts) is list and 0 < len(counts) <= N, "Bad histogram length")
    prev = -1
    total = 0
    for item in counts:
        require(type(item) is list and len(item) == 2, "Expected a history bin")
        mask, n = item
        require(type(mask) is int and prev < mask < 1 << len(OFFSETS)
                and type(n) is int and n > 0, "Bad history bin")
        total += n
        prev = mask
    require(total == N, "Missing starts")
    return counts


def trajectory(counts, anchor):
    """Use only observations from anchor through the current reading, inclusive."""
    require(type(anchor) is int and anchor in ANCHORS, "Unknown observation window")
    begin = OFFSETS.index(anchor)
    active = [(mask >> begin, n) for mask, n in sparse(counts)]
    baseline = sum(n for mask, n in active if mask & 1)
    for i, t in enumerate(OFFSETS[begin:]):
        bit = 1 << i
        protected = returned = acquired = missing = never = 0
        kept = lost = gained = first_pass = first_loss = 0
        for mask, n in active:
            now = mask & bit
            prior = mask & (bit-1)
            then = mask & (bit >> 1)
            if now:
                if prior == bit-1:
                    protected += n
                elif mask & 1:
                    returned += n
                else:
                    acquired += n
            elif prior:
                missing += n
            else:
                never += n
            if i:
                kept += n if then and now else 0
                lost += n if then and not now else 0
                gained += n if now and not then else 0
                first_loss += n if not now and prior == bit-1 else 0
                first_pass += n if now and not prior else 0
        right = protected+returned+acquired
        require(right+missing+never == N and (not i or right == kept+gained), "Bad success partition")
        yield dict(anchor=anchor, offset=t, elapsed=t-anchor, n=N, correct=right,
                   protected=protected, returned=returned, acquired=acquired, missing=missing, never=never,
                   baseline=baseline, shared=protected+returned, dropped=baseline-protected-returned,
                   kept=kept if i else None, lost=lost if i else None, gained=gained if i else None,
                   first_pass=first_pass if i else None, first_loss=first_loss if i else None)


def scores(row, panel):
    native = row["native"][panel]
    raw = components(row["scores"][panel], native)
    require(set(native) == set(PROGRAMS), "Expected all four native prompts")
    for program in PROGRAMS:
        r = native[program]
        require(r["n"] == N and 0 <= r["strict"] <= r["exact"] <= N, "Invalid native score")
        raw[program] = r["exact"]
        raw[program+"_strict"] = r["strict"]
    require(all(type(raw[k]) is int and 0 <= raw[k] <= N for k in METRICS), "Invalid count")
    return raw


def readings(report, grid):
    seed = report["seed"]
    for arm in ARMS:
        rows = report["arms"][arm]["rows"]
        require(len(rows) == len(OFFSETS), "Incomplete practice")
        for t, row in zip(OFFSETS, rows, strict=True):
            require(row["offset"] == t and row["step"] == START+t, "Unexpected reading")
            for panel in SPLITS:
                v = grid[arm, panel, t] = scores(row, panel)
                examples = min(t, CUT)*8
                yield dict(seed=seed, panel=panel, arm=arm, offset=t, step=START+t,
                           composition_examples=8*t, field_evaluated=examples,
                           field_applied=0 if arm == "sham" else examples, n=N, **v)


def overlap(report, grid):
    """Both means the two tests passed on the very same start."""
    keys = product(ARMS, SPLITS, OFFSETS, JOINT)
    rows = index(report["joint"], "arm panel offset external native",
                 ((a, p, t, x, y) for a, p, t, (x, y) in keys))
    for a, p, t, (x, y) in product(ARMS, SPLITS, OFFSETS, JOINT):
        raw = grid[a, p, t]
        counts = match(rows[a, p, t, x, y], raw[x], raw[y])
        raw[COMMON[x, y]] = counts["kept"]
        yield dict(seed=report["seed"], panel=p, arm=a, offset=t, external=x, native=y,
                   n=N, external_pass=raw[x], native_pass=raw[y], both=counts["kept"],
                   external_only=counts["lost"], native_only=counts["gained"], neither=counts["neither"])


def nested(vals):
    """Check joint and strict successes for an observation or an interval of observations."""
    for x, y, z in (("b_returned", "true_a", "path"), *((x, y, COMMON[x, y]) for x, y in JOINT)):
        require(max(0, vals[x]+vals[y]-N) <= vals[z] <= min(vals[x], vals[y]), "Incompatible overlap")
    require(vals["strict"] <= vals["path"] and vals["both_strict"] <= vals["both"]
            and all(vals[q+"_strict"] <= vals[q] for q in PROGRAMS), "Non-nested six-view count")


def histories(report, grid):
    raw = index(report["histories"], "arm panel metric", product(ARMS, SPLITS, METRICS))
    common = index(report["cohistories"], "arm panel external native",
                   ((a, p, x, y) for a, p, (x, y) in product(ARMS, SPLITS, JOINT)))
    for (a, p, x, y), r in common.items():
        raw[a, p, COMMON[x, y]] = r
    for a, p, anchor in product(ARMS, SPLITS, ANCHORS):
        chains = [trajectory(raw[a, p, m]["counts"], anchor) for m in HISTORIES]
        for j, items in enumerate(zip(*chains, strict=True), OFFSETS.index(anchor)):
            t = OFFSETS[j]
            active = dict(zip(HISTORIES, items, strict=True))
            for metric, row in active.items():
                require(row["correct"] == grid[a, p, t][metric], "History contradicts a reading")
                yield dict(seed=report["seed"], panel=p, arm=a, metric=metric, **row)
            for col in ("correct", "protected", "shared", "kept"):
                if col == "kept" and t == anchor:
                    continue
                nested({m: r[col] for m, r in active.items()})


def differences(report, grid):
    order = tuple(combinations(ARMS, 2))
    pairs = index(report["pairs"], "before after panel offset metric",
                  ((a, b, p, t, m) for (a, b), p, t, m in product(order, SPLITS, OFFSETS, METRICS)))
    for (a, b), p, t, m in product(CONTRASTS, SPLITS, OFFSETS, METRICS):
        x, y = sorted((a, b), key=ARMS.index)
        pair = match(pairs[x, y, p, t, m], grid[x, p, t][m], grid[y, p, t][m])
        require(t or pair["changed"] == 0, "Different initial starts")
        yield dict(seed=report["seed"], panel=p, offset=t, metric=m, contrast=a+"_minus_"+b,
                   n=N, **effect(pair, x == a))


def decisions(history):
    """Keep the lead over each control distinct from improvement within an arm."""
    rows = index(history, "seed panel arm anchor offset metric",
                 ((s, p, a, h, t, m) for s, p, a, h, t, m
                  in product(SEEDS, SPLITS, ARMS, ANCHORS, OFFSETS, HISTORIES) if t >= h))
    gates, rises = [], []
    for interface, original, strict in (("external", "path", "strict"), ("native", "BA", "BA_strict")):
        prior = [t for t in OFFSETS if t <= CUT+128]
        for s, p, a in product(SEEDS, SPLITS, ARMS):
            def at(t):
                return rows[s, p, a, 0, t, strict]

            high = max(at(t)["correct"] for t in prior)
            left, right = (at(t)["correct"] for t in OFFSETS[-2:])
            share = at(OFFSETS[-1])["kept"]
            rises.append(dict(seed=s, panel=p, arm=a, interface=interface, early_high=high,
                              at_4608=left, at_6144=right, shared=share,
                              margin=share-high, passed=int(min(left, right, share) > high)))
        for arm in ARMS:
            group = [r for r in rises if r["arm"] == arm and r["interface"] == interface]
            for r in group:
                r["all_six"] = int(all(x["passed"] for x in group))

        for t, col in ((CUT, "correct"), (CUT+128, "correct"), (2*CUT, "correct"), (2*CUT, "protected")):
            limits = {}
            for control, metric in product(("sham", "swap"), (original, strict)):
                margins = [rows[s, p, "target", CUT, t, metric][col] - rows[s, p, control, CUT, t, metric][col]
                           for s, p in product(SEEDS, SPLITS)]
                limits[control+("_original" if metric == original else "_strict")] = min(margins)
            gates.append(dict(interface=interface, offset=t, measure=col, **limits,
                              passed=int(min(limits.values()) > 0)))
        group = [r for r in gates if r["interface"] == interface]
        for r in group:
            r["sustained"] = int(all(x["passed"] for x in group))
    return gates, rises


def tables(reports):
    require(set(reports) == set(SEEDS), "Missing reader")
    out = {k: [] for k in SIZES}
    for seed in SEEDS:
        r = reports[seed]
        require(r["seed"] == seed and set(r["arms"]) == set(ARMS), "Unexpected reader")
        grid = {}
        out["series"].extend(readings(r, grid))
        out["joint"].extend(overlap(r, grid))
        out["history"].extend(histories(r, grid))
        out["effects"].extend(differences(r, grid))
    by_key = {}
    for r in out["effects"]:
        key = r["offset"], r["metric"], r["contrast"]
        by_key.setdefault(key, []).append(r["net"])
    for (offset, metric, contrast), values in by_key.items():
        out["signs"].append(dict(offset=offset, metric=metric, contrast=contrast, **direction(values)))
    out["gates"], out["late"] = decisions(out["history"])
    require({k: len(v) for k, v in out.items()} == SIZES, "Incomplete tables")
    return out


def study(root=ROOT):
    from .reader_sustain import verify
    reports = {}
    for seed in SEEDS:
        raw = json.loads((root/f"sustain-{seed}.json").read_bytes())
        verify(raw, root=root)
        reports[seed] = raw
    return tables(reports)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create all tables. Otherwise compare bytes.")
    args = parser.parse_args()
    files = {ROOT/f"sustain-{k}.csv": csv_bytes(rows) for k, rows in study().items()}
    if args.write:
        require(not any(path.exists() for path in files), "Existing table")
    for path, body in files.items():
        if args.write:
            with path.open("xb") as stream:
                stream.write(body)
        require(path.read_bytes() == body, "Different "+path.name)
        print(path.name, body.count(b"\n")-1)
