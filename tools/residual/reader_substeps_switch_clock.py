"""Charge the shared field history once and measure each native composition wave."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .reader_substeps_field_switch import FORKS, ROOT, SEEDS, STRIDE, load, require, table, waves
from .reader_substeps_prefix_clock import measure

PREFIX = ROOT/"p4-prefix-clock.json"
PREFIX_PIN = "42b4f88f5a2140516037a1c2331072cb33043d83b320537cae32ca1a1a340de7"


def offsets():
    require(file_sha256(PREFIX) == PREFIX_PIN, "Different shared prefix")
    return {record["step"]: max(row[-1] for row in record["times"])
            for record in json.loads(PREFIX.read_bytes()) if record["step"] in FORKS}


def history(count):
    """Follow execution order even as the two histories alternate."""
    require(type(count) is int and 1 <= count <= len(waves()), "Unknown wave")
    order = waves()[:count]
    runs = {fork: load(fork, max(start for f, start in order if f == fork)+STRIDE)
            for fork in set(f for f, _ in order)}
    return [[runs[fork][seed][(start-fork)//STRIDE] for seed in SEEDS] for fork, start in order]


def capture(groups, parent, sources):
    """Reconcile the time origin with the entire final field wave, including all three ACKs."""
    prefix = json.loads(PREFIX.read_bytes())[-1]
    ends = [json.loads(line) for line in (ROOT/"p4-49152.jsonl").read_bytes().splitlines()]
    base = [measure(parent, seed, run) for seed, run in zip(SEEDS, ends, strict=True)]
    origin = max(line[-1] for line in base)
    elapsed = offsets()[49152]
    require(prefix["pins"] == [r["sha256"] for r in ends]
            and prefix["times"] == [[v-origin+elapsed for v in row] for row in base], "Wrong origin")
    records = []
    for group, source in zip(groups, sources, strict=True):
        times = []
        for seed, run in zip(SEEDS, group, strict=True):
            path = source/str(seed)/"packet_route"/"run.json"
            require(file_sha256(path) == run["archive"]["run_sha256"], "Changed wave source")
            times.append([t-origin for t in measure(source, seed, run)])
        d = group[0]["design"]
        records.append(dict(fork=d["fork"], start=d["start"], pins=[r["sha256"] for r in group],
                            times=times))
    return records


def summary(groups, records):
    """Keep service time, gaps, and chronological wall time distinct."""
    require(0 < len(groups) == len(records) <= len(waves()), "Incomplete timeline")
    prior, used, costs, rates = 0, dict.fromkeys(FORKS, 0), [], []
    prefix = offsets()
    for (fork, start), group, entry in zip(waves()[:len(groups)], groups, records, strict=True):
        require(set(entry) == {"fork", "start", "pins", "times"}
                and (entry["fork"], entry["start"]) == (fork, start)
                and entry["pins"] == [b["sha256"] for b in group], "Wrong checkpoint or order")
        times = entry["times"]
        for seed, run, row in zip(SEEDS, group, times, strict=True):
            d = run["design"]
            first, ready, checked, ack = row
            require((d["seed"], d["fork"], d["start"], run["rows"][0]["step"]) ==
                    (seed, fork, start, start+STRIDE) and all(type(t) is int for t in row)
                    and prior <= first <= ready <= checked <= ack
                    and ready-first+1 >= run["elapsed"] and ack-checked+2 >= run["archive"]["seconds"],
                    "Impossible wave timing")
        begin, finish = min(r[0] for r in times), max(r[-1] for r in times)
        seconds = finish-begin
        require(seconds > 0, "Empty wave")
        used[fork] += seconds
        cost = prefix[fork]+used[fork]
        costs.append((fork, start+STRIDE, begin-prior, *(r[-1]-r[0] for r in times),
                      seconds, used[fork], cost, prefix[49152]+finish))
        prior = finish
        for family in ("familiar", "omitted"):
            changes = [b["rows"][0]["scores"]["fresh"]["native"]["cells"][family]["change"]
                       for b in group]
            kept = [c["retained"] for c in changes]
            new, lost = (sum(c[key] for c in changes) for key in ("gained", "lost"))
            rates.append((fork, start+STRIDE, family, *kept, new, lost,
                          f"{sum(kept)/seconds:.6f}", f"{sum(kept)/cost:.6f}"))
    return dict(
        cost=table("Fork|End|Gap|7612|7613|7614|Wave|Fork waves|With prefix|Elapsed", costs),
        rates=table("Fork|End|Family|7612 kept|7613 kept|7614 kept|New|Lost|Kept/wave s|Kept/with prefix s",
                    rates))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("count", type=int)
    p.add_argument("--sources", nargs="+", type=Path, help="Final field directory, then waves in launch order")
    args = p.parse_args()
    groups = history(args.count)
    if args.sources:
        data = capture(groups, args.sources[0], args.sources[1:])
        summary(groups, data)
        for item in data:
            print(json.dumps(item, separators=(",", ":")))
    else:
        data = [json.loads(line) for line in
                (ROOT/f"switch-clock-{args.count}.jsonl").read_bytes().splitlines()]
        print("\n\n".join(summary(groups, data).values()))
