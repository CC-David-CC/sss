"""Compare matched total practice separately from matched composition exposure."""

import argparse
from collections import Counter

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import ENDPOINTS, SEEDS, batches
from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_paired import ARCHES
from .reader_substeps_trajectories import cohort, linked, locations

CONTROLS = ("direct", "interleaved")


def boundaries(control, end, match):
    """Return cumulative staged and control steps, always at full saved boundaries."""
    require(control in CONTROLS and end in ENDPOINTS, "Unknown control or step")
    if match == "total":
        return end, end
    require(match == "composition" and end > 24576, "No matched composition reading")
    return end, (end-24576)*(2 if control == "interleaved" else 1)


def streams(seed, control, end, match):
    """Match ordered examples including minibatch partners, even inside partial epochs."""
    steps = boundaries(control, end, match)
    plans = [batches(seed, name, step) for name, step in zip(("staged", control), steps)]
    counts = [Counter(task for task, _ in plan) for plan in plans]
    for task in "VFC":
        left, right = ([ids for t, ids in plan if t == task] for plan in plans)
        n = min(len(left), len(right))
        require(left[:n] == right[:n], "Changed example order")
    if match == "composition":
        require(counts[0]["C"] == counts[1]["C"] > 0, "Unequal composition counts")
    if end == 49152 and control == "interleaved":
        require(counts[0] == counts[1], "Different final exposures")
    return [(count, digest(plan)) for count, plan in zip(counts, plans)]


def compare(staged, other, arch, control, end, match):
    """Compare the same initialization and tables. No model selection by performance."""
    require(arch in ARCHES and tuple(staged) == tuple(other) == SEEDS, "Missing cohort")
    steps = boundaries(control, end, match)
    budget, native, causal, paths, deltas = [], [], [], [], []
    for seed in SEEDS:
        pair = staged[seed], other[seed]
        for left, right in zip(*pair):
            linked(left, right)
        plans = streams(seed, control, end, match)
        for name, blocks, step, (counts, order) in zip(("staged", control), pair, steps, plans, strict=True):
            require(tuple(b["rows"][-1]["step"] for b in blocks) == tuple(s for s in ENDPOINTS if s <= step)
                    and all((b["design"]["seed"], b["design"]["arch"], b["design"]["schedule"]) ==
                            (seed, arch, name) for b in blocks)
                    and blocks[-1]["design"]["order"] == order
                    and sum(b["design"]["tokens"] for b in blocks) == 800*step, "Unmatched history")
            key = seed, name
            budget.append((*key, step, *(counts[t] for t in "VFC"), step*800,
                           f'{sum(b["rows"][-1]["train_s"] for b in blocks):.2f}',
                           f'{sum(b["elapsed"] for b in blocks):.2f}',
                           f'{sum(b["archive"]["seconds"] for b in blocks):.2f}'))
            panel = blocks[-1]["rows"][-1]["scores"]
            fresh = panel["fresh"]
            reuse = fresh["reuse"]["30"]
            paths.append((*key, *(fresh["fields"][k]["membership"]["strict"] for k in ("26", "29", "30")),
                          fresh["selection"]["conflict"]["membership"]["strict"],
                          reuse["free"]["omitted"]["membership"]["strict"],
                          reuse["shift"]["omitted"]["exact"], reuse["original"]["omitted"]["exact"]))
            for family in ("familiar", "omitted"):
                cell = fresh["native"]["cells"][family]
                q = cell["stages"][-1]
                loc = locations(cell, "native")
                exact = [panel[p]["native"]["cells"][family]["stages"][-1]["exact"]
                         for p in ("practice", "validation", "fresh")]
                require(("change" in cell) == (step > 12288), "Unexpected retention window")
                change = cell.get("change", {})
                native.append((*key, family, *exact, q["strict"], *(change.get(k, "—") for k in
                               ("retained", "lost", "gained")), loc["first"], loc["second"], loc["both"],
                               loc["exact_both"], q["stop"], f'{q["margin"]:.2f}'))
                causal.append((*key, family, *(q["edits"][k][part] for k in
                               ("key", "first", "second", "order", "alternative") for part in ("both", "flips")),
                               q["common"]["distinct"], q["common"]["most_common"]))
        for split in ("validation", "fresh"):
            for family in ("familiar", "omitted"):
                a, b = [blocks[-1]["rows"][-1]["scores"][split]["native"]["cells"][family]
                        for blocks in pair]
                # At equal C exposure the prior boundaries can have different C counts.
                kept = (a["change"]["retained"]-b["change"]["retained"]
                        if match == "total" and end > 12288 else "—")
                deltas.append((seed, split, family, a["stages"][-1]["exact"]-b["stages"][-1]["exact"],
                               a["membership"]["strict"]-b["membership"]["strict"], kept))
    return dict(
        budget=table("Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s", budget),
        native=table("Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|"
                     "Both|Exact there|Stop|Margin", native),
        causal=table("Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode", causal),
        paths=table("Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start", paths),
        deltas=table("Seed|Panel|Family|Exact difference|Strict difference|Kept difference", deltas))


def report(arch, control, end, match="total"):
    a, b = boundaries(control, end, match)
    return compare(cohort(arch, "staged", a), cohort(arch, control, b), arch, control, end, match)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arch", choices=ARCHES)
    p.add_argument("control", choices=CONTROLS)
    p.add_argument("end", type=int, choices=ENDPOINTS, help="Staged updates")
    p.add_argument("--match", choices=("total", "composition"), default="total")
    args = p.parse_args()
    print("\n\n".join(report(args.arch, args.control, args.end, args.match).values()))
