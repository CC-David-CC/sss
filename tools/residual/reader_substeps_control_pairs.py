"""Match direct and interleaved readers within a schedule and seed."""

import argparse

from .reader_substeps import require
from .reader_substeps_curricula import ARCHES, CONTROLS, ENDPOINTS, SEEDS, table
from .reader_substeps_trajectories import cohort, linked, locations

NEGATIVES = ("constant", "blind", "shifted", "identity", "first", "last", "fixed", "reversed")
EDITS = ("key", "first", "second", "order", "alternative")


def align(runs, schedule, end):
    require(schedule in CONTROLS and end in ENDPOINTS, "Unregistered control")
    require(set(runs) == set(ARCHES) and all(tuple(runs[a]) == SEEDS for a in ARCHES),
            "Missing reader")
    for seed in SEEDS:
        for arch in ARCHES:
            blocks = runs[arch][seed]
            require(tuple(b["rows"][-1]["step"] for b in blocks) == tuple(s for s in ENDPOINTS if s <= end)
                    and all((d["seed"], d["schedule"], d["arch"]) == (seed, schedule, arch)
                            for d in (b["design"] for b in blocks)), "Wrong history")
        for left, right in zip(*(runs[a][seed] for a in ARCHES), strict=True):
            linked(left, right)


def compare(runs, schedule, end):
    """Compare validated histories. Earlier value-only probes cannot measure composition."""
    align(runs, schedule, end)
    native, causal, checks, depth, cost = [], [], [], [], []
    for seed in SEEDS:
        for arch in ARCHES:
            blocks = runs[arch][seed]
            pair = seed, arch
            endpoint = blocks[-1]["rows"][-1]
            cost.append((*pair, sum(b["design"]["tokens"] for b in blocks),
                         f'{sum(b["rows"][-1]["train_s"] for b in blocks):.2f}',
                         f'{sum(b["elapsed"] for b in blocks):.2f}',
                         f'{sum(b["archive"]["seconds"] for b in blocks):.2f}'))
            panels = endpoint["scores"]
            for family in ("familiar", "omitted"):
                cell = panels["fresh"]["native"]["cells"][family]
                key = (*pair, family)
                q = cell["stages"][-1]
                loc = locations(cell, "native")
                scores = [panels[p]["native"]["cells"][family]["stages"][-1]
                          for p in ("practice", "validation", "fresh")]
                require(("change" in cell) == (end > 12288), "Wrong retention window")
                change = cell.get("change", {})
                native.append((*key, *(s["exact"] for s in scores), scores[1]["strict"], q["strict"],
                               *(change.get(k, "—") for k in ("retained", "lost", "gained")),
                               loc["first"], loc["second"], loc["both"], loc["exact_both"],
                               q["stop"], f'{q["margin"]:.2f}'))
                causal.append((*key, *(q["edits"][k][part] for k in EDITS for part in ("both", "flips")),
                               q["common"]["distinct"], q["common"]["most_common"]))
                checks.append((*key, *(cell["controls"][k]["strict"] for k in ("solver", *NEGATIVES))))
                for layer, stage in zip((2, 4, 6, 8), cell["stages"], strict=True):
                    for kind, names in (("relevant", EDITS[:3]), ("nuisance", EDITS[3:])):
                        group = stage["common"][kind]
                        require(group["pairs"] == len(names)*cell["membership"]["n"] and
                                all(group[k] == sum(stage["edits"][name][k] for name in names)
                                    for k in ("both", "flips")), "Inconsistent edit counts")
                    depth.append((*key, layer, *stage["native"], *stage["helper"], stage["exact"],
                                  stage["strict"], stage["common"]["relevant"]["both"],
                                  stage["common"]["nuisance"]["both"], f'{stage["margin"]:.2f}'))
    return dict(
        native=table("Seed|Reader|Family|Practice|Replay|Fresh|Replay strict|Fresh strict|Kept|Lost|New|"
                     "Row 1|Row 2|Both|Exact there|Stop|Margin", native),
        causal=table("Seed|Reader|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode", causal),
        checks=table("Seed|Reader|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse", checks),
        depth=table("Seed|Reader|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Relevant|Nuisance|Margin", depth),
        cost=table("Seed|Reader|Positions|Train s|Run s|Relay s", cost))


def report(schedule, end):
    return compare({a: cohort(a, schedule, end) for a in ARCHES}, schedule, end)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("schedule", choices=CONTROLS)
    parser.add_argument("end", type=int, choices=ENDPOINTS)
    args = parser.parse_args()
    print("\n\n".join(report(args.schedule, args.end).values()))
