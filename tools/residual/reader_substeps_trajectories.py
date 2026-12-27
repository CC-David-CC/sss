"""Read whole SUBSTEPS histories without selecting winners or pooling execution stacks."""

import argparse
import json

from sss.suites.ascii_school.reader_substeps import ENDPOINTS, READINGS, SCHEDULES, SEEDS
from .reader_ba_diagnostic import locations
from .reader_substeps import require, verify as value
from .reader_substeps_compare import verify as comparison
from .reader_substeps_fields import ROOT, verify as fields
from .reader_substeps_field_summary import table


def linked(old, new):
    """Match curricula and architectures at identical cumulative input budgets."""
    a, b = old["design"], new["design"]
    shared = ("seed", "initial", "parameters", "torch", "device", "panels", "practice", "recompute",
              "mini", "tokens", "start", "steps")
    require(all(a[k] == b[k] for k in shared), "Different starts, tables or budgets")
    if a["schedule"] == b["schedule"]:
        require(a["order"] == b["order"], "Different paired order")
    for k in ("fields", "composition", "omitted"):
        if k in a and k in b:
            require(a[k] == b[k], "Different practice")


def history(seed, arch, schedule, end=49152):
    require(seed in SEEDS and arch in ("packet", "sequence") and schedule in SCHEDULES
            and end in ENDPOINTS, "Unknown trajectory")
    blocks = []
    prefix = f"{seed}-{arch}-{schedule}"
    for step in ENDPOINTS:
        if schedule == "staged" and step == 12288:
            block = value(json.loads((ROOT/f"public-{prefix}.json").read_bytes()))
        elif schedule == "staged" and step == 24576:
            block = fields(json.loads((ROOT/f"fields-{prefix}.json").read_bytes()), blocks[-1])
        else:
            path = ROOT/f"compare-{prefix}-{step}.json"
            block = comparison(json.loads(path.read_bytes()), blocks[-1] if blocks else None)
        d = block["design"]
        require((d["seed"], d["arch"], d["schedule"]) == (seed, arch, schedule), "Wrong arm")
        blocks.append(block)
        if step == end:
            break
    require([r["step"] for b in blocks for r in b["rows"]] == [s for s in READINGS if s <= end]
            and sum(b["design"]["tokens"] for b in blocks) == 800*end, "Incomplete schedule")
    return blocks


def cohort(arch, schedule, end=49152):
    runs = {seed: history(seed, arch, schedule, end) for seed in SEEDS}
    require(len({r[0]["design"]["torch"] for r in runs.values()}) == 1, "Different stack")
    if (arch, schedule) != ("packet", "staged"):
        for seed, blocks in runs.items():
            for a, b in zip(history(seed, "packet", "staged", end), blocks, strict=True):
                linked(a, b)
    return runs


def retained(scores, name):
    counts = [scores[split]["native"]["cells"][name] for split in ("validation", "fresh")]
    return all(10*cell["change"]["retained"] >= 9*cell["membership"]["n"] for cell in counts)


def new_bounds(base, final):
    """Bound strict gains sustained across both final assessments relative to 24,576."""
    n = base["membership"]["n"]
    old = base["membership"]["strict"]
    kept = final["change"]["retained"]
    require(n == final["membership"]["n"] and 0 <= old <= n and
            0 <= kept <= final["membership"]["strict"] <= n, "Inconsistent intersection")
    return max(0, kept-old), min(kept, n-old)


def report(runs):
    return _tables(runs, ENDPOINTS)


def extended_cohort(end):
    """Continue all locked packet histories without widening the original benchmark."""
    from sss.suites.ascii_school.reader_substeps_extension import EXTENSIONS

    require(end in EXTENSIONS, "Unregistered continuation")
    steps = EXTENSIONS[:EXTENSIONS.index(end)+1]
    runs = cohort("packet", "staged")
    for seed, blocks in runs.items():
        for step in steps:
            path = ROOT/f"compare-{seed}-packet-staged-{step}.json"
            block = comparison(json.loads(path.read_bytes()), blocks[-1], extension=True)
            require(block["rows"][-1]["step"] == step, "Wrong continuation endpoint")
            blocks.append(block)
    return runs, ENDPOINTS+steps


def practice_gap(runs):
    """Contrast familiar practice and fresh results without interpreting attention as intervention."""
    rows = []
    for seed in SEEDS:
        for block in runs[seed][-2:]:
            end = block["rows"][-1]
            for panel, n in (("practice", 2304), ("fresh", 1728)):
                cell = end["scores"][panel]["native"]["cells"]["familiar"]
                exact = cell["stages"][-1]["exact"]
                h = locations(cell, "native")
                outside = h["exact_first_only"]+h["exact_first_miss"]
                require(cell["membership"]["n"] == n and outside == exact-h["exact_both"]
                        and 0 <= outside <= n-h["both"], "Wrong acquisition split")
                rows.append((seed, end["step"], panel, n, exact, f"{100*exact/n:.2f}",
                             h["first"], h["second"], h["both"], h["exact_both"], outside))
    return table("Seed|Step|Panel|N|Exact|Percent|Row 1|Row 2|Both|Exact there|Exact elsewhere", rows)


def extended_report(end):
    from .reader_substeps_stalls import triggers

    runs, endpoints = extended_cohort(end)
    flags = []
    for seed, blocks in runs.items():
        points = []
        for block in blocks[-2:]:
            scores = block["rows"][-1]["scores"]
            points.append(tuple(scores[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                                for p in ("practice", "fresh")))
        flags.append((seed, *points[0], *points[1], *triggers(points)))
    tables = _tables(runs, endpoints)
    tables["flags"] = table("Seed|Prior practice|Prior fresh|Practice|Fresh|Stall|Acquired", flags)
    if end == 73728:
        tables["fit_gap"] = practice_gap(runs)
    return tables


def _tables(runs, endpoints):
    require(tuple(runs) == SEEDS and len({(b["design"]["arch"], b["design"]["schedule"])
            for blocks in runs.values() for b in blocks}) == 1, "Mixed or incomplete cohort")
    acquisition, edits, reads, use, timing, solve, orders = [], [], [], [], [], [], []
    rates, controls, layers, field = [], [], [], []
    for seed, blocks in runs.items():
        require(tuple(b["rows"][-1]["step"] for b in blocks) == endpoints and
                all(b["design"]["seed"] == seed for b in blocks), "Incomplete history")
        current = blocks[-1]
        for row in current["rows"]:
            v = row["scores"]["fresh"]["fields"]["26"]
            q = v["stages"][-1]
            reads.append((seed, row["step"], f'{row["interval"]["C"]["mean"][0]:.4f}',
                          v["block4"]["right"], q["parts"]["symbol"], q["stop"], q["exact"],
                          q["strict"], v["change"]["retained"], v["change"]["lost"], v["change"]["gained"]))
        final = current["rows"][-1]["scores"]
        fresh = final["fresh"]
        earlier = blocks[1]["rows"][-1]["scores"]["fresh"]
        elapsed = sum(b["elapsed"] for b in blocks)
        charged = elapsed+sum(b["archive"]["seconds"] for b in blocks)
        path = fresh["reuse"]["30"]
        field.append((seed, *(fresh["fields"][p]["stages"][-1]["exact"] for p in ("26", "29", "30")),
                      fresh["selection"]["conflict"]["membership"]["strict"],
                      *(path[k]["omitted"]["exact"] for k in ("free", "shift", "original")),
                      path["free"]["omitted"]["membership"]["strict"]))
        for name in ("familiar", "omitted"):
            for split in ("practice", "validation", "fresh"):
                cell = final[split]["native"]["cells"][name]
                q = cell["stages"][-1]
                delta = cell["change"]
                acquisition.append((seed, name, split, cell["membership"]["n"], q["exact"],
                                    q["strict"], delta["retained"], delta["lost"], delta["gained"]))
            cell = fresh["native"]["cells"][name]
            q = cell["stages"][-1]
            lo, hi = new_bounds(earlier["native"]["cells"][name], cell)
            rates.append((seed, name, lo, hi, f"{lo/elapsed:.4f}", f"{hi/elapsed:.4f}",
                          f"{lo/charged:.4f}", f"{hi/charged:.4f}"))
            if name == "omitted":
                for block, stage in zip((2, 4, 6, 8), cell["stages"], strict=True):
                    layers.append((seed, block, *stage["native"], *stage["helper"], stage["exact"],
                                   f'{stage["margin"]:.2f}', *(f'{stage["edits"][k]["state"]:.1f}'
                                   for k in ("key", "order"))))
            a, t = (locations(cell, key) for key in ("native", "helper"))
            use.append((seed, name, a["first"], a["second"], a["both"], a["exact_both"],
                        a["first_only"], a["exact_first_only"], t["first"], t["second"],
                        q["stop"], f'{q["margin"]:.3f}'))
            edits.append((seed, name, *(count for key in ("key", "first", "second", "order", "alternative")
                                        for count in (q["edits"][key]["both"], q["edits"][key]["flips"]))))
            checks = cell["controls"]
            controls.append((seed, name, *(checks[k]["exact"] for k in ("solver", "constant", "blind",
                                 "shifted", "identity", "first", "last", "fixed", "reversed"))))
            solve.append((seed, name, q["common"]["distinct"], q["common"]["most_common"],
                          *(checks[k]["strict"] for k in ("solver", "constant", "blind", "shifted",
                                                           "identity", "first", "last", "fixed", "reversed")),
                          retained(final, name)))
        for subset in ("equal", "different"):
            pair = fresh["native"]["order"][subset]
            orders.append((seed, subset, pair["n"], pair["flips"], pair["both"]))
        t = [current[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
        t.extend([current["rows"][-1]["train_s"], sum(r["probe_s"] for r in current["rows"]),
                  current["save_s"], current["elapsed"], current["archive"]["seconds"],
                  sum(b["rows"][-1]["train_s"] for b in blocks), sum(b["elapsed"] for b in blocks),
                  sum(b["archive"]["seconds"] for b in blocks)])
        timing.append((seed, *(f"{v:.2f}" for v in t)))
    return dict(rates=table("Seed|Programs|Low|High|Low/s|High/s|Charged low/s|Charged high/s", rates),
                layers=table("Seed|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Margin|Key distance|Order distance", layers),
                field=table("Seed|Value|Destination|Next key|Conflict strict|Final|Shift|Original|Path strict", field),
                controls=table("Seed|Programs|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse", controls),
                acquisition=table("Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New", acquisition),
                edits=table("Seed|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips", edits),
                reads=table("Seed|Step|C loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New", reads),
                use=table("Seed|Programs|Row 1|Row 2|Both|Exact|First only|Exact|Trace 1|Trace 2|Stop|Margin", use),
                solve=table("Seed|Programs|Distinct|Mode|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate", solve),
                orders=table("Seed|Endpoints|N|Flips|Both", orders),
                timing=table("Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|All train|All elapsed|All archive", timing))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arch", choices=("packet", "sequence"))
    p.add_argument("schedule", choices=SCHEDULES)
    p.add_argument("--extension", type=int, help="Separate registered staged packet continuation")
    args = p.parse_args()
    if args.extension is not None:
        if (args.arch, args.schedule) != ("packet", "staged"):
            p.error("Only the staged packet reader has registered extensions")
        tables = extended_report(args.extension)
    else:
        tables = report(cohort(args.arch, args.schedule))
    print("\n\n".join(tables.values()))
