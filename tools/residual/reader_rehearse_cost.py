"""Account for REHEARSE training work, continuous retention and shared wall time."""

import argparse
from itertools import product
import json
from math import fsum

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import (
    ASSISTED, ARMS, OFFSETS, SEEDS, WITHDRAW, assigned,
)
from .reader_key_verify import fields
from .reader_prevention_timeline import index
from .reader_rehearse_fit import shared
from .reader_rehearse_timeline import ROOT, emit, load
from .reader_relabel_tables import unique
from .reader_signal import valid_time

WINDOW = OFFSETS[OFFSETS.index(WITHDRAW):]
WAVES = range(len(ARMS))
EXAMPLES = (OFFSETS[-1] + WITHDRAW)*8
US = 1_000_000


def retention(counts):
    """A success at both endpoints need not survive the intervening probes."""
    first = shared(counts, OFFSETS, [0])
    end = shared(counts, OFFSETS, WINDOW[-1:])
    kept = shared(counts, OFFSETS, WINDOW)
    at_both = shared(counts, OFFSETS, [WINDOW[0], WINDOW[-1]])
    old = shared(counts, OFFSETS, (0, *WINDOW))
    return dict(initial=first, final=end, continuous=kept, new=kept-old,
                initial_outside=first-old, returned=at_both-kept)


def duration_us(begin, end):
    require(type(begin) is int and type(end) is int and 0 <= begin < end, "Invalid receipt clock")
    return end-begin


def arm_cost(report, arm_name, record):
    seed = report["seed"]
    arm = report["arms"][arm_name]
    fields(record, ("wave", "seed", "arm", "start", "end", "audit", "checked"))
    w = record["wave"]
    require(w in WAVES and record["seed"] == seed and
            arm["wave"] == w and assigned(seed, w) == arm_name == record["arm"], "Wrong rotation")
    require([s["offset"] for s in arm["snapshots"]] == list(ASSISTED), "Missing saved state")
    run = duration_us(record["start"], record["end"])/US
    audit = duration_us(record["audit"], record["checked"])/US
    require(record["end"] <= record["audit"] and run >= arm["elapsed"], "Inconsistent wall time")
    rows = arm["rows"]
    require(tuple(r["offset"] for r in rows) == OFFSETS, "Missing readings")
    train = rows[-1]["train_s"]
    probe = fsum(r["probe_s"] for r in rows)
    save = fsum(s["seconds"] for s in arm["snapshots"])
    timed = [train, save, probe, *arm["timing"].values()]
    require(all(map(valid_time, timed)) and fsum(timed) <= arm["elapsed"], "Bad accounting")
    metrics = {}
    for label, key in (("BA", "BA_strict"), ("AA", "AA_strict"), ("AB", "AB_strict"),
                       ("BB", "BB_strict"), ("caller", "strict")):
        hist, = (x["counts"] for x in report["histories"]
                 if (x["arm"], x["panel"], x["metric"]) == (arm_name, "fresh", key))
        r = retention(hist)
        metrics.update({f"{label}_{k}": v for k, v in r.items()})
    return dict(wave=w, seed=seed, arm=arm_name, **arm["timing"], train=train, probes=probe,
                save=save, other=arm["elapsed"]-fsum(timed), elapsed=arm["elapsed"],
                dispatch=run, until_audit=(record["audit"]-record["end"])/US, audit=audit,
                peak_bytes=arm["peak"], saved_bytes=sum(s["size"] for s in arm["snapshots"]),
                examples_per_train_s=EXAMPLES/train, **metrics,
                BA_new_per_train_s=metrics["BA_new"]/train)


def union_us(spans):
    """Count each occupied microsecond once. Touching endpoints do not overlap."""
    last = total = 0
    for a, b in sorted(spans):
        duration_us(a, b)
        total += max(0, b-max(a, last))
        last = max(b, last)
    return total


def throughput(label, costs, clock, archives, failed):
    """Use one common wall clock. Never sum concurrent arm elapsed times."""
    runs = [(r["start"], r["end"]) for r in clock]
    audits = [(r["audit"], r["checked"]) for r in clock]
    storage = [(r["start"], r["checked"]) for r in archives]
    retries = [(r["start"], r["end"]) for r in failed]
    busy = runs+audits+storage
    active = union_us(runs)
    verify = sum(duration_us(a, b) for a, b in audits)
    archive = sum(duration_us(a, b) for a, b in storage)
    work = union_us(busy)
    require(work == active+verify+archive, "Overlapping audit or offload")
    all_work = busy+retries
    span = duration_us(min(a for a, _ in all_work), max(b for _, b in all_work))
    occupied = union_us(all_work)
    seconds = span/US
    train = fsum(r["train"] for r in costs)
    n = len(costs)
    new = sum(r["BA_new"] for r in costs)
    lost = sum(r["BA_initial_outside"] for r in costs)
    return dict(wave=label, readers=n, updates=n*OFFSETS[-1], passes=n*EXAMPLES//8,
                examples=n*EXAMPLES, positions=n*EXAMPLES*100, summed_train_s=train,
                concurrent_run_s=active/US, audit_s=verify/US, archive_s=archive/US,
                failed_attempts=len(failed), failed_extra_s=(occupied-work)/US,
                uncovered_s=(span-occupied)/US, wall_s=seconds, examples_per_wall_s=n*EXAMPLES/seconds,
                BA_n=96*n, BA_continuous=sum(r["BA_continuous"] for r in costs),
                BA_new=new, BA_initial_outside=lost, BA_new_per_wall_s=new/seconds,
                BA_net_per_wall_s=(new-lost)/seconds)


def tables(reports, wall):
    fields(reports, SEEDS)
    fields(wall, ("runs", "archives", "failed"))
    for name, items in wall.items():
        require(type(items) is list, "Expected a receipt list")
        for r in items:
            require(type(r) is dict and type(r.get("wave")) is int and type(r.get("seed")) is int
                    and (name != "archives" or type(r.get("offset")) is int), "Invalid receipt ID")
    runs = index(wall["runs"], "wave seed", product(WAVES, SEEDS))
    files = index(wall["archives"], "wave seed offset", product(WAVES, SEEDS, ASSISTED))
    for r in wall["failed"]:
        fields(r, ("wave", "seed", "stage", "start", "end"))
        require(r["wave"] in WAVES and r["seed"] in SEEDS
                and r["stage"] in ("launch", "run", "audit", "archive"), "Unknown failure")
        duration_us(r["start"], r["end"])
    rows, waves = [], []
    prior = 0
    seals = set()
    for wave in WAVES:
        group = [runs[wave, s] for s in SEEDS]
        errors = [r for r in wall["failed"] if r["wave"] == wave]
        require(min(r["start"] for r in group+errors) >= prior, "Overlapping waves")
        require(max(r["end"] for r in group) <= min(r["audit"] for r in group),
                "Audit began while training")
        prior = max(r["checked"] for r in group)
        copies = []
        for seed in SEEDS:
            name = assigned(seed, wave)
            report = reports[seed]
            require(report["seed"] == seed, "Wrong source")
            rows.append(arm_cost(report, name, runs[wave, seed]))
            for s in report["arms"][name]["snapshots"]:
                f = files[wave, seed, s["offset"]]
                fields(f, ("wave", "seed", "offset", "sha256", "start", "checked"))
                require(f["sha256"] == s["sha256"] and f["start"] >= prior, "Wrong offload")
                require(f["sha256"] not in seals, "Repeated snapshot")
                seals.add(f["sha256"])
                prior = f["checked"]
                copies.append(f)
        require(all(r["end"] <= prior for r in errors), "Attempt after clearance")
        waves.append(throughput(wave, rows[-len(SEEDS):], group, copies, errors))
    waves.append(throughput("all", rows, wall["runs"], wall["archives"], wall["failed"]))
    return dict(cost=rows, throughput=waves)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    ledger = json.loads((ROOT/"rehearse-wall.json").read_bytes(), object_pairs_hook=unique)
    out = tables(load(), ledger)
    emit(out, args.write)
    print("Verified", len(out["cost"]), "arms and", len(out["throughput"]), "wall summaries")
