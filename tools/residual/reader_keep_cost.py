"""Charge KEEP for both branches, verified reads and the union of dispatch intervals."""

import argparse
from itertools import product
from math import fsum

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ASSISTED, SEEDS, assigned
from .reader_keep import SIDES, read, verify
from .reader_keep_effects import AFTER, N, checked
from .reader_keep_summary import BRANCHES
from .reader_keep_tables import references, tables as paired
from .reader_key_verify import fields
from .reader_prevention_timeline import index
from .reader_rehearse_cost import US, WAVES, duration_us, union_us
from .reader_rehearse_timeline import ARMS, ROOT, load
from .reader_substeps_lag_loss import csv_bytes

UPDATES = 3072
EXAMPLES = UPDATES*2*8


METRICS = ("BA", "BA_strict", "path", "strict")


def gain(counts, previous, sham):
    """Measure the same initially missed starts twice. Never multiply marginal rates."""
    pairs = checked(counts, previous, sham)
    required = (1 << AFTER.index(1536)) | (1 << AFTER.index(3072))
    bins = [0, 0, 0, 0]
    for off, on, n in pairs:
        if not off & 1:
            bins[int(off & required == required) + 2*int(on & required == required)] += n
    neither, off_only, on_only, both = bins
    return dict(eligible=sum(bins), discard=off_only+both, keep=on_only+both,
                both=both, discard_only=off_only, keep_only=on_only, neither=neither, net=on_only-off_only)


def acquisitions(prior, reports, seconds):
    require(seconds > 0, "Wrong denominator")
    base, forks = references(prior), references(reports)
    for arm, metric in product(ARMS, METRICS):
        group = []
        for s in SEEDS:
            key = (s, arm, "fresh", metric)
            result = gain(forks[key], base[key], arm == "sham")
            group.append(result)
            yield dict(seed=s, arm=arm, metric=metric, n=N, **result,
                       opportunity=int(result["eligible"] > 0), keep_s=seconds,
                       net_per_keep_s=result["net"]/seconds)
        total = {k: sum(r[k] for r in group) for k in group[0]}
        yield dict(seed="all", arm=arm, metric=metric, n=N*len(SEEDS), **total,
                   opportunity=int(total["eligible"] > 0), keep_s=seconds,
                   net_per_keep_s=total["net"]/seconds)


def components(branch):
    train = branch["rows"][-1]["train_s"]
    scoring = fsum(r["probe_s"] for r in branch["rows"])
    result = dict(restore_s=branch["restore_s"], split_s=branch["split_s"],
                  verify_s=branch["verify_s"], train_s=train, scoring_s=scoring)
    require(0 < train and fsum(result.values()) <= branch["elapsed"]+1.e-8,
            "Branch accounting exceeds observed duration")
    result.update(elapsed_s=branch["elapsed"], other_s=max(0., branch["elapsed"]-fsum(result.values())),
                  examples_per_train_s=EXAMPLES/train)
    return result


def checked_span(r, keys):
    fields(r, ("wave", "start", "end", *keys))
    require(type(r["wave"]) is int and r["wave"] in WAVES and
            ("seed" not in keys or type(r["seed"]) is int and r["seed"] in SEEDS), "Bad wave or seed")
    return duration_us(r["start"], r["end"])


def receipts(prior, reports, ledger):
    fields(ledger, ("fetch", "runs", "failed", "other"))
    require(all(type(v) is list for v in ledger.values()), "Expected lists")
    for r in ledger["fetch"]:
        checked_span(r, ("seed", "offset", "sha256", "size"))
        require(type(r["offset"]) is int and type(r["size"]) is int, "Bad source")
    for r in ledger["runs"]:
        checked_span(r, ("seed", "arm", "audit", "checked"))
        require(type(r["audit"]) is int and r["end"] <= r["audit"], "Premature audit")
        duration_us(r["audit"], r["checked"])
    for key, phases in (("failed", ("fetch", "launch", "run", "audit")),
                        ("other", ("prefer", "recode"))):
        for r in ledger[key]:
            checked_span(r, ("stage",))
            require(r["stage"] in phases, "Unrecognized interval")

    copies = index(ledger["fetch"], "wave seed offset", product(WAVES, SEEDS, ASSISTED))
    runs = index(ledger["runs"], "wave seed", product(WAVES, SEEDS))
    ends, seen = [], set()
    for w in WAVES:
        start = min(r["start"] for k in ("fetch", "failed") for r in ledger[k] if r["wave"] == w)
        require(not ends or start >= ends[-1], "Overlapping waves")
        order = start
        for seed in SEEDS:
            arm = assigned(seed, w)
            snaps = prior[seed]["arms"][arm]["snapshots"]
            require(tuple(s["offset"] for s in snaps) == ASSISTED, "Wrong saved states")
            for s in snaps:
                r = copies[w, seed, s["offset"]]
                require(order <= r["start"] and s["sha256"] not in seen and r["sha256"] == s["sha256"]
                        and r["size"] == s["size"], "Misordered or incorrect archive fetch")
                seen.add(s["sha256"])
                order = r["end"]
        group = [runs[w, seed] for seed in SEEDS]
        require(order <= min(r["start"] for r in group) and
                max(r["end"] for r in group) <= min(r["audit"] for r in group), "Wrong phase order")
        for r in group:
            s = r["seed"]
            arm = assigned(s, w)
            pair = reports[s]["arms"][arm]
            require(r["arm"] == arm and pair["wave"] == w and
                    (r["end"]-r["start"])/US >= pair["elapsed"], "Wrong pair receipt")
        ends.append(max(r["checked"] for r in group))
        require(all(r["end"] <= ends[-1] for r in ledger["failed"] if r["wave"] == w),
                "Failure outside the observed wave")
        later = sorted((r["start"], r["end"]) for r in ledger["other"] if r["wave"] == w)
        for a, b in later:
            require(a >= ends[-1] and w < max(WAVES), "Other work overlaps KEEP or follows the study")
            ends[-1] = b
    return runs


def wall(label, ledger, rows):
    """Include handbacks and waits. Also report elapsed time without separate studies."""
    def select(key):
        return [r for r in ledger[key] if label == "all" or r["wave"] == label]

    def periods(key):
        return [(r["start"], r["end"]) for r in select(key)]

    runs = periods("runs")
    audits = [(r["audit"], r["checked"]) for r in select("runs")]
    fetch = periods("fetch")
    failures = periods("failed")
    solo = sum(b-a for a, b in audits+fetch)
    primary = union_us(runs+audits+fetch)
    require(primary == solo+union_us(runs), "Concurrent fetch, audit or training")
    events = runs+audits+fetch+failures
    total = max(b for _, b in events)-min(a for a, _ in events)
    occupied = union_us(events)
    other = periods("other") if label == "all" else []
    split = {k: sum(r['end']-r['start'] for r in ledger['other'] if r['stage'] == k)/US
             if label == 'all' else 0. for k in ('prefer', 'recode')}
    excluded = sum(b-a for a, b in other)
    require(union_us(events+other) == occupied+excluded <= total, "Overlapping secondary studies")
    seconds = (total-excluded)/US
    require(len(rows) == 2*len(runs), "Missing branch costs")
    examples = len(rows)*EXAMPLES
    answer = dict(wave=label, branches=len(rows), updates=len(rows)*UPDATES, examples=examples,
                  positions=examples*100, summed_train_s=fsum(r["train_s"] for r in rows),
                  archive_fetch_s=union_us(fetch)/US, concurrent_dispatch_s=union_us(runs)/US,
                  audit_s=union_us(audits)/US, failed_attempts=len(failures),
                  failed_extra_s=(occupied-primary)/US, gaps_s=(total-occupied-excluded)/US,
                  prefer_s=split['prefer'], recode_s=split['recode'], other_studies_s=excluded/US,
                  full_s=total/US, keep_s=seconds,
                  examples_per_wall_s=examples/seconds)
    for metric in ("BA_strict", "strict"):
        delta = sum((1 if r["branch"] == "keep" else -1)*r[metric+"_continuous"] for r in rows)
        answer[metric+"_net"] = delta
        answer[metric+"_net_per_wall_s"] = delta/seconds
    return answer


def tables(prior, reports, ledger):
    runs = receipts(prior, reports, ledger)
    effects = paired(prior, references(reports))["progress"]
    endpoint = {(r["seed"], r["arm"], r["metric"]): r for r in effects
                if r["elapsed"] == UPDATES and r["panel"] == "fresh"}
    pairs, branches, waves = [], [], []
    for w in WAVES:
        group = []
        for s in SEEDS:
            a = assigned(s, w)
            pair, event = reports[s]["arms"][a], runs[w, s]
            tag = dict(wave=w, seed=s, arm=a)
            pairs.append(dict(**tag, setup_s=pair["setup_s"], peak_bytes=pair["peak"],
                              elapsed_s=pair["elapsed"], dispatch_s=(event["end"]-event["start"])/US,
                              audit_s=(event["checked"]-event["audit"])/US))
            for side in SIDES:
                choice = BRANCHES[side]
                row = dict(**tag, branch=choice, **components(pair[side]))
                for m in ("BA_strict", "strict", "AA_strict", "AB_strict", "BB_strict"):
                    r = endpoint[s, a, m]
                    row[m+"_initial"] = r["initial"]
                    row[m+"_final"] = r[choice]
                    row[m+"_continuous"] = r[choice+"_continuous"]
                group.append(row)
        branches.extend(group)
        waves.append(wall(w, ledger, group))
    waves.append(wall("all", ledger, branches))
    return dict(cost=branches, dispatch=pairs, throughput=waves,
                acquisition=list(acquisitions(prior, reports, waves[-1]["keep_s"])))


def study(root=ROOT):
    prior = load(root)
    reports = {s: verify(read(root/f"keep-{s}.json"), prior[s]) for s in SEEDS}
    return tables(prior, reports, read(root/"keep-wall.json"))


def emit(results, write, root=ROOT):
    files = {root/f"keep-{k}.csv": csv_bytes(v) for k, v in results.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in files), "Existing output")
    for path, raw in files.items():
        if write:
            with path.open("xb") as f:
                f.write(raw)
        require(not path.is_symlink() and path.read_bytes() == raw, f"Different {path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    emit(study(), args.write)
