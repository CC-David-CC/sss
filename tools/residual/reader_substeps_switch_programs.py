"""Which strict passes cross into BA? Diagnose adjacent matched switch readings."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.reader_compose import KEYS, program_set
from .reader_substeps_field_switch import FORKS, ROOT, SEEDS, STRIDE, load, require, table
from .reader_substeps_switch_pairs import PANELS, TABLES, masks, reconcile, summarize

N = TABLES*len(KEYS)
PROGRAMS = ("AA", "AB", "BB", "BA")


def split(flags):
    """In prepare(), the familiar vector is table-major, then AA/AB/BB, then key."""
    require(program_set(False) == ((0, 0), (0, 1), (1, 1)), "Changed fold")
    keys = len(KEYS)
    familiar, omitted = flags["familiar"], flags["omitted"]
    require(len(familiar) == 3*N and len(omitted) == N and
            all(type(x) is int and x in (0, 1) for x in (*familiar, *omitted)), "Invalid group flags")
    result = {name: [] for name in PROGRAMS[:3]}
    for start in range(0, 3*N, 3*keys):
        for j, name in enumerate(PROGRAMS[:3]):
            result[name].extend(familiar[start+j*keys:start+(j+1)*keys])
    return dict(result, BA=omitted)


def reverse_errors(different, errors, ba_right, n):
    """Bounds on wrong BA outputs equal to the correct AB answer, including stop."""
    total, flips, both = (different[k] for k in ("n", "flips", "both"))
    require(all(type(k) is int for k in (total, flips, both, errors, ba_right, n))
            and 0 <= both <= flips <= total <= n and 0 <= errors <= n and both <= ba_right <= n,
            "Invalid different-answer pair")
    # Every identical response is a reversed-answer error if AB was right.
    # The two counts differ only on requests where AB itself failed.
    same = total-flips
    lo, hi = max(0, same-errors), min(n-ba_right, total-both, same+errors)
    require(lo <= hi, "Inconsistent AB and BA scores")
    return lo, hi


def check_point(native, counts):
    """Reconstruct each family total and check consequences of an exhaustive familiar pass."""
    a, b = (native["cells"][k]["stages"][-1] for k in ("familiar", "omitted"))
    require(set(counts) == set(PROGRAMS) and all(type(k) is int and 0 <= k <= N for k in counts.values())
            and sum(counts[k] for k in PROGRAMS[:3]) == a["strict"] <= a["exact"] <= 3*N
            and counts["BA"] == b["strict"] <= b["exact"] <= N
            and max(counts["AA"], counts["BB"]) <= b["exact"], "Invalid program totals")
    equal, diff = (native["order"][k] for k in ("equal", "different"))
    require(equal["n"]+diff["n"] == N and 0 <= equal["both"] <= equal["n"]-equal["flips"] <= equal["n"]
            and equal["both"]+diff["both"] <= b["exact"], "Broken order split")
    if a["edits"]["order"]["both"] == 3*N:
        require(a["exact"] == 3*N and counts["AB"] == N and counts["BB"] == b["exact"]
                and counts["AA"] >= 2*b["exact"]-N, "Impossible perfect familiar split")
    errors = min(3*N-a["exact"], N-counts["AB"])
    if errors == 0:
        require(equal["both"]+diff["both"] == b["exact"] and
                equal["both"] == equal["n"]-equal["flips"], "AB perfect but paired scores disagree")
    lo, hi = reverse_errors(diff, errors, b["exact"], N)
    return (a["exact"], b["exact"], errors, equal["n"], equal["flips"], equal["both"],
            diff["n"], diff["flips"], diff["both"], lo, hi)


def selected(runs, seed, end):
    require(type(end) is int and 2*STRIDE <= end <= FORKS[1]-FORKS[0] and end % STRIDE == 0,
            "Need two matched composition readings")
    result = []
    for fork in FORKS:
        first, last = runs[fork][seed][-2:]
        for block, offset in ((first, end-STRIDE), (last, end)):
            cfg = block["design"]
            require((cfg["seed"], cfg["fork"], block["rows"][0]["step"]) ==
                    (seed, fork, fork+offset), "Wrong endpoint order")
            result.append(block)
    return result


def capture(runs, sources, end):
    out = {}
    for seed in SEEDS:
        blocks = selected(runs, seed, end)
        flags = [masks(source/str(seed)/"packet_route", block)
                 for source, block in zip(sources, blocks, strict=True)]
        panels = {}
        for panel in PANELS:
            groups = [split(item[panel]) for item in flags]
            panels[panel] = {k: summarize([g[k] for g in groups], len(KEYS)) for k in PROGRAMS}
        out[str(seed)] = dict(pins=[b["sha256"] for b in blocks], panels=panels)
    return dict(end=end, seeds=out)


def report(runs, record, end):
    require(set(record) == {"end", "seeds"} and record["end"] == end
            and set(record["seeds"]) == set(map(str, SEEDS)), "Wrong comparison")
    breakdown, order, changes = [], [], []
    for seed in SEEDS:
        blocks = selected(runs, seed, end)
        r = record["seeds"][str(seed)]
        require(set(r) == {"pins", "panels"} and r["pins"] == [b["sha256"] for b in blocks]
                and set(r["panels"]) == set(PANELS), "Wrong sources")
        for panel in PANELS:
            measures = [b["rows"][0]["scores"][panel]["native"] for b in blocks]
            data = r["panels"][panel]
            require(set(data) == set(PROGRAMS), "Missing program")
            points, kept = [{} for _ in blocks], [{}, {}]
            for name in PROGRAMS:
                hist = data[name]["patterns"]
                totals = [sum(n for j, n in enumerate(hist) if bit & j) for bit in (8, 4, 2, 1)]
                joint = reconcile(data[name], totals, len(KEYS))
                for point, total in zip(points, totals, strict=True):
                    point[name] = total
                for k in range(2):
                    kept[k][name] = joint[0]+joint[k+1]
                changes.append((seed, panel, name, *joint))
            diagnoses = [check_point(m, point) for m, point in zip(measures, points, strict=True)]
            for i, fork in enumerate(FORKS):
                idx = 2*i+1
                cells = measures[idx]["cells"]
                require(sum(kept[i][k] for k in PROGRAMS[:3]) == cells["familiar"]["change"]["retained"]
                        and kept[i]["BA"] == cells["omitted"]["change"]["retained"], "Wrong retention")
                breakdown.append((seed, panel, fork, *(v for k in PROGRAMS for v in
                                  (points[idx-1][k], points[idx][k], kept[i][k]))))
                order.append((seed, panel, fork, *diagnoses[idx]))
    return dict(
        programs=table("Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|"
                       "BA prior|Now|Kept", breakdown),
        orders=table("Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|"
                     "Reverse min|Max", order),
        shifts=table("Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|"
                     "Wins|Ties|Losses", changes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=range(2*STRIDE, FORKS[1]-FORKS[0]+1, STRIDE))
    parser.add_argument("--sources", nargs=4, type=Path, metavar=("EARLY1", "EARLY2", "LATE1", "LATE2"))
    args = parser.parse_args()
    runs = {f: load(f, f+args.end) for f in FORKS}
    if args.sources:
        data = capture(runs, args.sources, args.end)
        report(runs, data, args.end)
        print(json.dumps(data, separators=(",", ":")))
    else:
        data = json.loads((ROOT/f"switch-programs-{args.end}.json").read_bytes())
        print("\n\n".join(report(runs, data, args.end).values()))
