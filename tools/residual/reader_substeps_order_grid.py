"""Join complete practice-order cohorts to the historical unrotated readers."""

import argparse
import json

from sss.suites.ascii_school.reader_substeps_order import COMMON, ENDS, FIELD_PINS, SEEDS, blocks, grid
from .reader_ba_diagnostic import locations
from .reader_compose import check_score
from .reader_substeps import require
from .reader_substeps_field_switch import symbols
from .reader_substeps_field_summary import table
from .reader_substeps_order_cost import ROOT, audit
from .reader_substeps_order_pairs import common_grid
from .reader_substeps_stalls import triggers
from .reader_substeps_summary import milestones
from .reader_substeps_trajectories import cohort, retained


def join(original, extra, end):
    """Use each of the five field checkpoints three times and each continuation once."""
    require(end in ENDS and tuple(original) == SEEDS
            and all(len(v) == end//12288 for v in original.values()), "Incomplete original cohort")
    require(tuple(extra) == tuple(b for b in blocks() if b[3] <= end), "Missing order cells")
    marks = tuple(q for q in ENDS if q <= end)
    runs = {}
    claimed = set()
    for cell in grid():
        i, s, phase = cell
        field = original[i][1] if i == s else extra[i, s, 0, 24576]
        if i == s:
            require(field["sha256"] == FIELD_PINS[i], "Different original")
        before = field
        arm = []
        for j, step in enumerate(marks, 2):
            if i == s and not phase:
                run = original[i][j]
                require(run["design"]["schedule"] == "staged", "Wrong historical comparison")
            else:
                run = extra[cell+(step,)]
                require(run["design"]["schedule"] == "order" and run["design"]["block"] == [*cell, step],
                        "Wrong order arm")
            d = run["design"]
            require(d["parent"] == before["sha256"] and d["boundary"] == before["rows"][-1]["model"]
                    and d["seed"] == i and d["arch"] == "packet" and run["rows"][-1]["step"] == step,
                    "Different history")
            require(run["sha256"] not in claimed, "Duplicate continuation")
            claimed.add(run["sha256"])
            arm.append(run)
            before = run
        runs[cell] = arm
    return runs


def measure(runs):
    require(tuple(runs) == grid(), "Incomplete rotation")
    counts, curves, paths, edits, losses, gates = {}, [], [], [], [], []
    controls, contrasts, flips = [], [], []
    changes = ("key", "first", "second", "order", "alternative")
    for cell, runs_for_cell in runs.items():
        marks = [b["rows"][-1]["step"] for b in runs_for_cell]
        require(marks in ([36864], [36864, 49152]), "Wrong readings")
        points, reads = [], []
        for step, b in zip(marks, runs_for_cell, strict=True):
            scores = b["rows"][-1]["scores"]
            fresh = scores["fresh"]
            points.append(tuple(scores[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                                for p in ("practice", "fresh")))
            v = fresh["fields"]["26"]
            reads.append(v["membership"]["strict"])
            selection = fresh["selection"]["conflict"]["membership"]["strict"]
            losses.append((*cell, step, reads[-1], selection, *(fresh["reuse"][k]["free"][q]["membership"]["strict"]
                          for k in ("26", "30") for q in ("familiar", "omitted"))))
            for name in ("familiar", "omitted"):
                obj = fresh["native"]["cells"][name]
                last = obj["stages"][-1]
                n = obj["membership"]["n"]
                check_score(last, n, False)
                symbol, stop, exact = symbols(last, n), last["stop"], last["exact"]
                flips.append((*cell, step, name, n, symbol, stop-exact, exact,
                              n-stop, *(last["edits"][e]["flips"] for e in changes)))
                loc = locations(obj, "native")
                traces = locations(obj, "helper")
                paths.append((*cell, step, name, loc["first"], loc["second"], loc["both"], loc["exact_both"],
                              traces["first"], traces["second"], last["stop"], last["exact"]))
                edits.append((*cell, step, name, *(last["edits"][e]["both"] for e in changes),
                              last["common"]["distinct"], last["common"]["most_common"], f'{last["margin"]:.2f}'))
                baseline = obj["controls"]
                controls.append((*cell, step, name, *(baseline[k]["exact"] for k in
                                 ("solver", "constant", "blind", "shifted", "identity", "first", "last",
                                  "fixed", "reversed")), baseline["reversed"]["strict"]))
                for p in ("practice", "validation", "fresh"):
                    view = scores[p]["native"]["cells"][name]
                    delta = view["change"]
                    curves.append((*cell, step, name, p, view["stages"][-1]["exact"], view["membership"]["strict"],
                                   delta["retained"], delta["lost"], delta["gained"]))
        if len(marks) == 2:
            gates.append((*cell, *points[0], *points[1], *triggers(points), retained(scores, "omitted"),
                          all(n < 576 for n in reads)))
        if cell[1] == COMMON:
            counts[cell] = points[-1][1]
    for (init, stream, phase), arm in runs.items():
        if phase:
            base = runs[init, stream, 0]
            for left, right in zip(base, arm, strict=True):
                a, b = [r["rows"][-1]["scores"]["fresh"]["native"]["cells"] for r in (left, right)]
                for name in ("familiar", "omitted"):
                    x, y = (c[name]["stages"][-1]["exact"] for c in (a, b))
                    contrasts.append((init, stream, phase, left["rows"][-1]["step"], name, x, y, y-x))
    result = {
        "contrasts": table("Init|Stream|Phase|Step|Orders|Phase 0|Rotated|Difference", contrasts),
        "controls": table("Init|Stream|Phase|Step|Orders|Solver|Constant|Blind|Shift|ID|First|Last|Fixed|Reverse|Strict", controls),
        "common": table("Init|Phase|Fresh|Init mean|Phase mean|Grand mean|Interaction",
                        [(*r[:3], *(f"{v:.2f}" for v in r[3:])) for r in common_grid(counts)]),
        "curves": table("Init|Stream|Phase|Step|Orders|Panel|Exact|Strict|Kept|Lost|New", curves),
        "paths": table("Init|Stream|Phase|Step|Orders|Row 1|Row 2|Both|Correct there|Trace 1|Trace 2|Stop|Exact", paths),
        "edits": table("Init|Stream|Phase|Step|Orders|Key|Op 1|Op 2|Order|Alternative|Distinct|Mode|Margin", edits),
        "flips": table("Init|Stream|Phase|Step|Orders|N|Symbol bounds|Stop only|Both|Missing stop|"
                       "Key|Op 1|Op 2|Order|Alternative", flips),
        "skills": table("Init|Stream|Phase|Step|Value|Selection|Value loop|BA|Key loop|BA", losses),
    }
    if gates:
        require(len(gates) == len(grid()), "Missing second boundary")
        result["gates"] = table("Init|Stream|Phase|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|BA|Low V", gates)
    return result


def histories(end):
    require(end in ENDS, "Wrong endpoint")
    clocks = json.loads((ROOT/f"order-cost-{end}.json").read_bytes())
    previous = json.loads((ROOT/f"order-cost-{end-12288}.json").read_bytes())
    require(len(previous) == (4 if end == ENDS[0] else 16) and clocks[:len(previous)] == previous, "Revised prior clock")
    extra, costs = audit(clocks)
    original = cohort("packet", "staged", end)
    prefixes = [v[0] for v in original.values()] + [extra[b] for b in blocks()[:2]]
    require(all(milestones(r["rows"])["retained"] is not None for r in prefixes), "Check single-read baseline")
    return join(original, extra, end), costs


def report(end):
    runs, costs = histories(end)
    tables = measure(runs)
    tables["times"] = costs
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=ENDS)
    for title, content in report(parser.parse_args().end).items():
        print(title, content, sep="\n")
