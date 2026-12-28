"""Count protection, returns and losses on the same starts as reminders end."""

import argparse
from itertools import combinations, product
import json

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_prevention import ARMS, LAGS, METRICS, OFFSETS as TIMES, SPLITS
from sss.suites.ascii_school.reader_signal import START
from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_coast_contrasts import effect
from .reader_signal_contrasts import N, ROOT, components, direction, match
from .reader_substeps_lag_loss import csv_bytes

TIMING = (("early", "late"), ("swap_early", "swap_late"))
QUESTIONS = (*TIMING, ("early", "swap_early"), ("late", "swap_late"),
             *((a, "sham") for a in ARMS[1:]), ("early", "swap_late"), ("late", "swap_early"))
SIZES = dict(series=240, history=1680, effects=3360, lag=252, signs=560, practice=120, gates=28)


def calendar(arm, offset):
    """Count *applied* field updates, excluding matched work that was discarded."""
    require(arm in ARMS and type(offset) is int and 0 <= offset <= TIMES[-1], "Bad clock")
    start = 0 if arm.endswith("early") else 16
    dose = 0 if arm == "sham" else max(0, min(offset-start, 16))
    return dict(dose=dose, since_last=offset-start-dose if dose else None)


def trajectory(counts):
    """Only a pass at every measured point counts as uninterrupted protection."""
    require(len(counts) == 1 << len(TIMES)
            and all(type(x) is int and 0 <= x <= N for x in counts) and sum(counts) == N, "Bad history histogram")
    active = [(mask, n) for mask, n in enumerate(counts) if n]
    for j, offset in enumerate(TIMES):
        protected = returned = acquired = missing = never = 0
        lost = gained = first_pass = first_loss = kept = 0
        new = 1 << j
        for mask, n in active:
            now, then = bool(mask & new), bool(mask & (new >> 1))
            prior = mask & (new-1)
            if now:
                if prior == new-1:
                    protected += n
                elif mask & 1:
                    returned += n
                else:
                    acquired += n
                if j:
                    kept += n * then
                    gained += n * (not then)
                    first_pass += n * (not prior)
            elif prior:
                missing += n
                lost += n * then
                first_loss += n * (prior == new-1)
            else:
                never += n
        total = protected+returned+acquired
        require(total+missing+never == N and (not j or kept+gained == total), "Bad decomposition")
        yield dict(offset=offset, n=N, correct=total, protected=protected, returned=returned,
                   acquired=acquired, missing=missing, never=never,
                   kept=kept if j else None, lost=lost if j else None, gained=gained if j else None,
                   first_loss=first_loss if j else None, first_pass=first_pass if j else None)


def index(rows, fields, domain):
    """Reject a duplicate even when it would silently replace an equal record."""
    keys = fields.split()
    lookup = {tuple(r[k] for k in keys): r for r in rows}
    require(len(rows) == len(lookup) and lookup.keys() == set(domain), "Bad matched population")
    return lookup


def history_rows(report, scores):
    source = index(report["histories"], "arm panel metric", product(ARMS, SPLITS, METRICS))
    for arm, panel, metric in product(ARMS, SPLITS, METRICS):
        line = source[arm, panel, metric]["counts"]
        series = list(trajectory(line))
        for i, r in enumerate(series):
            t = r["offset"]
            require(r["correct"] == scores[arm, panel, t][metric], "History and scores disagree")
            if i and metric in ("path", "strict"):
                row = report["arms"][arm]["rows"][i]["scores"][panel]
                raw = row["programs"]["BA"]["arms"]["self_full"]["change"]
                pair = raw["original" if metric == "path" else "strict"]
                require(all(r[k] == pair[k] for k in ("kept", "gained", "lost")), "Wrong interval")
            yield dict(seed=report["seed"], panel=panel, arm=arm, metric=metric,
                       **calendar(arm, t), **r)


def deltas(report, scores):
    """Compare early minus late and each intervention minus its controls."""
    pairs = index(report["pairs"], "before after panel offset metric",
                  ((*ab, p, t, m) for ab, p, t, m in product(combinations(ARMS, 2), SPLITS, TIMES, METRICS)))
    for (a, b, p, t, m), r in pairs.items():
        match(r, scores[a, p, t][m], scores[b, p, t][m])
        if t == 0 or (t <= 16 and {a, b} <= {"late", "swap_late", "sham"}):
            require(r["lost"] == r["gained"] == 0, "Inactive starts changed")
    for (a, b), p, t, m in product(QUESTIONS, SPLITS, TIMES, METRICS):
        x, y = sorted((a, b), key=ARMS.index)
        pair = match(pairs[x, y, p, t, m], scores[x, p, t][m], scores[y, p, t][m])
        yield dict(seed=report["seed"], panel=p, offset=t, metric=m, contrast=a+"_minus_"+b,
                   n=N, **effect(pair, x == a))


def equal_lag(report, scores):
    pairs = index(report["lag_pairs"], "before after panel before_offset after_offset metric",
                  ((*ab, p, *ts, m) for ab, p, ts, m in product(TIMING, SPLITS, LAGS, METRICS)))
    for (a, b), p, (s, t), m in product(TIMING, SPLITS, LAGS, METRICS):
        pair = match(pairs[a, b, p, s, t, m], scores[a, p, s][m], scores[b, p, t][m])
        require(calendar(a, s) == calendar(b, t), "Unmatched reminder history")
        yield dict(seed=report["seed"], panel=p, early_offset=s, late_offset=t,
                   since_last=s-16, metric=m, contrast=a+"_minus_"+b, n=N, **effect(pair, True))


def practice(seed, arm, updates):
    require(len(updates) == TIMES[-1], "Incomplete practice")
    active = measured = 0
    for offset in range(TIMES[-1]+1):
        if offset:
            row = updates[offset-1]
            require(type(row["applied"]) is bool, "Missing intervention switch")
            active += row["applied"]
            measured += row["field"] is not None
        clock = calendar(arm, offset)
        require(active == clock["dose"] and measured == min(32, offset), "Wrong intervention")
        if offset in TIMES:
            yield dict(seed=seed, arm=arm, offset=offset, step=START+offset, **clock,
                       composition_examples=8*offset, field_evaluated=8*measured,
                       field_applied=8*active, field_discarded=8*(measured-active))


def decisions(signs):
    """Assess the three preregistered times separately and require agreement for persistence."""
    probes = (32, 64, 128)
    keys = {(a+"_minus_"+b, m, t) for (a, b), m, t in product(QUESTIONS, METRICS, TIMES)}
    rows = index(signs, "contrast metric offset", keys)
    for m in METRICS:
        for moment in (*probes, "all"):
            times = probes if moment == "all" else (moment,)

            def passes(comparison, expected=1):
                return all(rows[comparison, m, t]["common"] == expected for t in times)

            def specific(name):
                return all(passes(name+"_minus_"+other) for other in ("swap_"+name, "sham"))

            yield dict(metric=m, offset=moment, early_advantage=int(passes("early_minus_late")),
                       late_advantage=int(passes("early_minus_late", -1)),
                       early_specific=int(specific("early")), late_specific=int(specific("late")))


def tables(reports):
    require(set(reports) == set(SEEDS), "Expected all three histories")
    out = {key: [] for key in SIZES}
    for seed in SEEDS:
        report = reports[seed]
        require(seed == report["seed"] and set(report["arms"]) == set(ARMS), "Unexpected history")
        grid = {}
        for arm in ARMS:
            data = report["arms"][arm]
            out["practice"].extend(practice(seed, arm, data["updates"]))
            for t, r in zip(TIMES, data["rows"], strict=True):
                require(t == r["offset"] and r["step"] == START+t, "Probe mismatch")
                for p in SPLITS:
                    scores = components(r["scores"][p], r["native"][p])
                    grid[arm, p, t] = scores
                    out["series"].append(dict(seed=seed, panel=p, arm=arm, offset=t, step=START+t,
                                              **calendar(arm, t), n=N, **scores))
        out["history"].extend(history_rows(report, grid))
        out["effects"].extend(deltas(report, grid))
        out["lag"].extend(equal_lag(report, grid))
    by_key = {}
    for r in out["effects"]:
        key = r["offset"], r["metric"], r["contrast"]
        by_key.setdefault(key, []).append(r["net"])
    for (offset, metric, contrast), values in by_key.items():
        require(len(values) == 6, "Missing direction")
        out["signs"].append(dict(offset=offset, metric=metric, contrast=contrast, **direction(values)))
    out["gates"].extend(decisions(out["signs"]))
    require({k: len(v) for k, v in out.items()} == SIZES, "Incomplete projection")
    return out


def study(root=ROOT):
    from .reader_prevention import verify

    records = {}
    for seed in SEEDS:
        record = json.loads((root/f"prevention-{seed}.json").read_bytes())
        verify(record, root)
        records[seed] = record
    return tables(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create tables once. Otherwise check bytes.")
    args = parser.parse_args()
    files = {ROOT/f"prevention-{k}.csv": csv_bytes(rows) for k, rows in study().items()}
    if args.write:
        require(not any(path.exists() for path in files), "Existing table")
    for path, body in files.items():
        if args.write:
            with path.open("xb") as dest:
                dest.write(body)
        require(path.read_bytes() == body, "Different "+path.name)
        print(path.name, body.count(b"\n")-1)
