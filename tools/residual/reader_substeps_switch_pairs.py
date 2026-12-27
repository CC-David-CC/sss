"""Compare sustained native performance at the two predeclared field contrasts."""

import argparse
import json
from pathlib import Path

from hashlib import sha256
from sss.records import digest
from sss.suites.ascii_school.reader_substeps_field_switch import FORKS, PINS, readings
from .reader_substeps import SEEDS, aggregates, require
from .reader_substeps_field_pairs import PANELS
from .reader_substeps_field_recovery import histogram
from .reader_substeps_field_switch import ROOT, load, table
from .reader_substeps_stalls import triggers
from . import reader_substeps_switch_clock as clock

WIDTH = {"familiar": 36, "omitted": 12}
TABLES = 48


def summarize(rows, width):
    """Masks are table-major, then program, then key, as in reader_compose_eval.prepare."""
    require(width in WIDTH.values(), "Unknown family")
    counts = histogram(rows, TABLES*width)
    diffs = [c*d-a*b for a, b, c, d in zip(*rows, strict=True)]
    delta = [0]*(2*width+1)
    for i in range(0, len(diffs), width):
        delta[width+sum(diffs[i:i+width])] += 1
    return dict(patterns=counts, differences=delta)


def reconcile(summary, totals, width):
    """Match four marginals independently of adjacent 3,072-step turnover."""
    require(set(summary) == {"patterns", "differences"} and width in WIDTH.values(), "Wrong summary")
    hist, delta = summary["patterns"], summary["differences"]
    require(len(hist) == 16 and len(delta) == 2*width+1
            and all(type(v) is int and v >= 0 for v in hist+delta)
            and sum(hist) == TABLES*width and sum(delta) == TABLES, "Wrong bins")
    require([sum(k for i, k in enumerate(hist) if flag & i) for flag in (8, 4, 2, 1)] == totals,
            "Wrong checkpoint counts")
    shared, early, late = hist[15], sum(hist[12:15]), sum(hist[3:15:4])
    neither = sum(hist)-shared-early-late
    gains = sum(i*k for i, k in enumerate(delta[width:]))
    losses = sum(i*k for i, k in enumerate(delta[width::-1]))
    require(gains <= late and losses <= early and gains-losses == late-early,
            "Wrong table differences")
    return (shared, early, late, neither, late-early,
            sum(delta[width+1:]), delta[width], sum(delta[:width]))


def endpoints(runs, seed, match):
    """Always use early first, then late. Never select by observed outcome."""
    result = []
    for fork in FORKS:
        by_step = {r["rows"][0]["step"]: r for r in runs[fork][seed]}
        for step in readings(fork, match):
            block = by_step[step]
            cfg = block["design"]
            require((cfg["schedule"], cfg["seed"], cfg["fork"], cfg["field_parent"]) ==
                    ("p4_compose", seed, fork, PINS[fork][seed]), "Wrong checkpoint")
            result.append(block)
    return result


def masks(path, public):
    """Recreate the sealed public reading before using any private flags."""
    raw = (path/"run.json").read_bytes()
    require(sha256(raw).hexdigest() == public["archive"]["run_sha256"], "Changed source recording")
    run = json.loads(raw)
    row, = run["rows"]
    require(row == json.loads((path/f'step-{row["step"]}.json').read_bytes())
            and (path/"archive.ok").read_bytes() == (path/"ready").read_bytes()
            and (path/"archive.ok").read_text().split() == [public["sha256"], str(public["archive"]["size"])],
            "Missing archive receipt or changed reading")
    flags = {p: {name: row["scores"][p]["native"]["cells"][name]["groups"] for name in WIDTH}
             for p in PANELS}
    prior = {}
    aggregates(run["boundary"], prior)
    aggregates(row["scores"], prior)
    require(digest(run) == public["archive"]["aggregate"], "Changed public aggregate")
    return flags


def reduce(runs, sources, match):
    out = {}
    for seed in SEEDS:
        selected = endpoints(runs, seed, match)
        flags = [masks(base/str(seed)/"packet_route", block)
                 for base, block in zip(sources, selected, strict=True)]
        counts = {p: {name: summarize([f[p][name] for f in flags], width)
                      for name, width in WIDTH.items()} for p in PANELS}
        out[str(seed)] = dict(pins=[r["sha256"] for r in selected], counts=counts)
    return dict(match=match, seeds=out)


def report(runs, record, match):
    require(set(record) == {"match", "seeds"} and record["match"] == match
            and set(record["seeds"]) == set(map(str, SEEDS)), "Wrong cohort")
    paired, flags, ranges = [], [], []
    offsets = {(p, name): [] for p in PANELS for name in WIDTH}
    for seed in SEEDS:
        selected = endpoints(runs, seed, match)
        row = record["seeds"][str(seed)]
        require(set(row) == {"pins", "counts"} and row["pins"] == [r["sha256"] for r in selected]
                and set(row["counts"]) == set(PANELS), "Changed endpoints or panels")
        scores = [r["rows"][0]["scores"] for r in selected]
        passes = {}
        for p in PANELS:
            require(set(row["counts"][p]) == set(WIDTH), "Missing family")
            for name, width in WIDTH.items():
                totals = [s[p]["native"]["cells"][name]["membership"]["strict"] for s in scores]
                counts = reconcile(row["counts"][p][name], totals, width)
                kept = [counts[0]+v for v in counts[1:3]]
                passes[p, name] = [10*k >= 9*TABLES*width for k in kept]
                offsets[p, name].append(counts[4])
                paired.append((seed, p, name, *kept, *counts))
        for i, fork in enumerate(FORKS):
            samples = scores[2*i:2*i+2]
            points = [tuple(s[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                            for p in ("practice", "fresh")) for s in samples]
            lost = all(s["fresh"]["fields"]["26"]["membership"]["strict"] < 576 for s in samples)
            flags.append((seed, fork, *points[0], *points[1], *triggers(points), lost,
                          *(all(passes[p, name][i] for p in PANELS) for name in WIDTH)))
    for (p, name), values in offsets.items():
        direction = "late" if min(values) > 0 else "early" if max(values) < 0 else "unresolved"
        ranges.append((p, name, min(values), max(values), direction))
    return dict(
        paired=table("Seed|Panel|Family|Early|Late|Shared|Early only|Late only|Neither|Late minus early|"
                     "Table wins|Ties|Losses", paired),
        flags=table("Seed|Fork|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|V below half twice|"
                    "Familiar gate|BA gate", flags),
        ranges=table("Panel|Family|Minimum|Maximum|Consistent sign favors", ranges))


def sustained_rates(groups, records, record, match):
    """Charge each fork's prefix and verified waves for the two milestone intersections."""
    clock.summary(groups, records)
    runs = {f: {s: [] for s in SEEDS} for f in FORKS}
    used = dict.fromkeys(FORKS, 0)
    prefix = clock.offsets()
    for group, entry in zip(groups, records, strict=True):
        fork = entry["fork"]
        times = entry["times"]
        used[fork] += max(t[-1] for t in times) - min(t[0] for t in times)
        for run in group:
            runs[fork][run["design"]["seed"]].append(run)
    for fork in FORKS:
        require(runs[fork][SEEDS[0]] and runs[fork][SEEDS[0]][-1]["rows"][0]["step"] ==
                readings(fork, match)[1], "Clock must end at both comparison endpoints")
    report(runs, record, match)
    rows = []
    for i, fork in enumerate(FORKS):
        seconds = prefix[fork] + used[fork]
        for family in WIDTH:
            mask = 12 if i == 0 else 3
            kept = []
            for seed in SEEDS:
                hist = record["seeds"][str(seed)]["counts"]["fresh"][family]["patterns"]
                kept.append(sum(n for flags, n in enumerate(hist) if flags & mask == mask))
            rows.append((fork, family, *kept, sum(kept), prefix[fork], used[fork], seconds,
                         f"{sum(kept)/used[fork]:.6f}", f"{sum(kept)/seconds:.6f}"))
    return table("Fork|Family|7612|7613|7614|Retained|Prefix s|Waves s|Total s|"
                 "Retained/waves s|Retained/total s", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("match", choices=("composition", "total"))
    parser.add_argument("--sources", nargs=4, type=Path, metavar=("EARLY1", "EARLY2", "LATE1", "LATE2"))
    parser.add_argument("--rates", action="store_true", help="Include verified milestone costs")
    args = parser.parse_args()
    if args.sources and args.rates:
        parser.error("Use --rates with the saved aggregate")
    histories = {f: load(f, readings(f, args.match)[1]) for f in FORKS}
    if args.sources:
        result = reduce(histories, args.sources, args.match)
        report(histories, result, args.match)
        print(json.dumps(result, separators=(",", ":")))
    else:
        result = json.loads((ROOT/f"switch-pairs-{args.match}.json").read_bytes())
        print("\n\n".join(report(histories, result, args.match).values()))
        if args.rates:
            count = sum((readings(f, args.match)[1]-f)//clock.STRIDE for f in FORKS)
            records = [json.loads(line) for line in (ROOT/f"switch-clock-{count}.jsonl").read_bytes().splitlines()]
            print("\n"+sustained_rates(clock.history(count), records, result, args.match))
