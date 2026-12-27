"""Compare the six staged single-read blocks before any field practice."""

import json
from math import isclose, isfinite

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS
from .reader_substeps import SIZES, STEPS, require
from .reader_substeps_field_summary import table
from .reader_substeps_fields import ROOT
from .reader_substeps_summary import milestones, read
from .reader_substeps_trajectories import cohort, linked, new_bounds

ARCHES = ("packet", "sequence")


def table_counts(c, n, packet, sequence):
    """Check that the reported table wins and dispersion can fit the margins."""
    positive, negative, sd = c["packet_ahead"], c["sequence_ahead"], c["table_sd"]
    size, delta = n//24, packet-sequence
    # Every table difference is an integer in [-24, 24]. Its square has the
    # same parity. A win consumes at least one exclusive retained group.
    require(type(sd) in (int, float) and isfinite(sd) and 0 <= sd <= 25, "Invalid table deviation")
    squares = sd**2*(size-1)+delta**2/size
    require(positive+c["tied"]+negative == size
            and positive <= packet and negative <= sequence
            and positive-min(24*negative, sequence) <= delta <= min(24*positive, packet)-negative
            and isclose(squares, round(squares), rel_tol=0, abs_tol=1e-7)
            and (round(squares)-delta) % 2 == 0
            and positive+negative <= round(squares) <= min(24*(packet+sequence), 576*(positive+negative)),
            "Impossible table differences")


def load():
    return {arch: cohort(arch, "staged", 12288) for arch in ARCHES}


def pairs(runs):
    require(set(runs) == set(ARCHES) and all(tuple(runs[a]) == SEEDS for a in ARCHES), "Missing pair")
    for seed in SEEDS:
        left, right = (runs[a][seed] for a in ARCHES)
        require(len(left) == len(right) == 1, "Expected value block only")
        packet, sequence = left[0], right[0]
        linked(packet, sequence)
        for arch, r in zip(ARCHES, (packet, sequence), strict=True):
            cfg = r["design"]
            require((cfg["arch"], cfg["seed"], cfg["schedule"]) == (arch, seed, "staged")
                    and tuple(row["step"] for row in r["rows"]) == STEPS, "Wrong value arm")
        yield seed, packet, sequence


def intersections(runs, overlaps):
    entries = []
    for (seed, a, b), record in zip(pairs(runs), overlaps, strict=True):
        require(record["seed"] == seed and record["reports"] == dict(packet=digest(a), sequence=digest(b))
                and set(record["counts"]) == set(SIZES), "Mismatched overlap")
        for split, n in SIZES.items():
            c = record["counts"][split]
            both, packet, sequence, neither = (c[k] for k in ("both", "packet_only", "sequence_only", "neither"))
            require(all(type(v) is int and v >= 0 for k, v in c.items() if k != "table_sd")
                    and both+packet+sequence+neither == n,
                    "Impossible counts")
            table_counts(c, n, packet, sequence)
            for arm, r, unique in (("packet", a, packet), ("sequence", b, sequence)):
                end = read(r["rows"][-1], split)
                lo, hi = new_bounds(read(r["rows"][0], split), end)
                require(end["change"]["retained"] == both+unique and lo <= c[arm+"_new"] <= hi,
                        "Inconsistent retained groups")
            entries.append((seed, split, both, packet, sequence, neither, c["packet_new"], c["sequence_new"],
                            c["packet_ahead"], c["tied"], c["sequence_ahead"], f'{c["table_sd"]:.2f}'))
    return table("Seed|Panel|Both|P only|S only|Neither|P new|S new|P wins|Ties|S wins|SD", entries)


def report(runs, overlaps):
    overlap = intersections(runs, overlaps)
    fresh = {record["seed"]: record["counts"]["fresh"] for record in overlaps}
    trajectory, selected, stages, edits, paths, controls, rates, contrasts = [], [], [], [], [], [], [], []
    responses, transitions, copies = [], [], []
    for seed, packet, sequence in pairs(runs):
        for i, step in enumerate(STEPS):
            entry = [seed, f"{step:,}"]
            for run in (packet, sequence):
                row = run["rows"][i]
                cell = read(row, "fresh")
                entry.extend((read(row, "practice")["stages"][-1]["exact"], cell["block4"]["right"],
                              cell["stages"][-1]["exact"], cell["membership"]["strict"]))
            trajectory.append(entry)
        retained = []
        for arch, r in zip(ARCHES, (packet, sequence), strict=True):
            rows = r["rows"]
            m = milestones(rows)
            for row in rows:
                if row["step"]:
                    v = read(row, "fresh")
                    delta = v["change"]
                    transitions.append((seed, arch, row["step"], delta["retained"], delta["lost"], delta["gained"],
                                        f'{row["interval"][0]:.4f}', f'{row["train_s"]:.2f}', f'{row["elapsed"]:.2f}'))
                if row["step"] not in (0, 2304, 6144, 9216, 12288):
                    continue
                v = read(row, "fresh")
                last = v["stages"][-1]
                responses.append((seed, arch, row["step"], last["common"]["distinct"],
                                  last["common"]["most_common"], last["parts"]["symbol"], last["stop"],
                                  v["block4"]["right"], v["block4"]["right_exact"],
                                  last["edits"]["key"]["both"], last["edits"]["key"]["flips"],
                                  last["edits"]["order"]["both"], last["edits"]["order"]["flips"]))
            end = rows[-1]
            panel = end["scores"]["fresh"]
            cell = read(end, "fresh")
            d = cell["change"]
            q = cell["stages"][-1]
            replay = read(end, "validation")
            retained.append(d["retained"])
            selected.append((seed, arch, m["fit"] or "—", m["retained"] or "—", m["sustained"], m["delayed"],
                             replay["membership"]["strict"], replay["change"]["retained"],
                             d["retained"], d["lost"], d["gained"]))
            parts, location = q["parts"], cell["block4"]
            copies.append((seed, arch, q["exact"], parts["symbol_only"], parts["stop_only"], parts["neither"],
                           location["right"], location["right_exact"], SIZES["fresh"]-location["right"],
                           location["missed_exact"]))
            for j, layer in enumerate(cell["stages"], 1):
                p = layer["parts"]
                stages.append((seed, arch, j*2, p["key"], p["operation"], p["row"], f'{layer["mass"][0]:.4f}',
                               layer["helper"][0],
                               p["symbol"], layer["stop"], layer["exact"], f'{layer["margin"]:.2f}'))
            for edit in ("key", "first", "order", "alternative"):
                x = q["edits"][edit]
                p = q["parts"]["pairs"][edit]
                edits.append((seed, arch, edit, x["both"], x["flips"], p["symbol_both"], p["symbol_flips"],
                              f'{x["state"]:.2f}', f'{p["route_l1"]:.3f}'))
            calls = panel["reuse"]["26"]
            for name in ("familiar", "omitted"):
                free = calls["free"][name]
                native = panel["native"]["cells"][name]
                paths.append((seed, arch, name, free["valid"], free["first"], free["exact"], free["both"],
                              free["lost_after_first"], free["membership"]["strict"], calls["shift"][name]["exact"],
                              calls["original"][name]["exact"], native["stages"][-1]["exact"],
                              native["membership"]["strict"]))
            negative = cell["controls"]
            controls.append((seed, arch, q["common"]["distinct"], q["common"]["most_common"],
                             *(negative[k]["strict"] for k in ("solver", "identity", "constant", "fixed",
                                                               "blind", "shifted"))))
            new = fresh[seed][arch+"_new"]
            charged = r["elapsed"]+r["archive"]["seconds"]
            rates.append((seed, arch, new, *(f"{v:.3f}" for v in
                          (r["setup_s"], r["split_s"], end["train_s"], sum(x["probe_s"] for x in rows),
                           r["save_s"], r["elapsed"], r["archive"]["seconds"], new/r["elapsed"], new/charged))))
        after = [read(r["rows"][-1], "fresh") for r in (packet, sequence)]
        before = [read(r["rows"][STEPS.index(2304)], "fresh") for r in (packet, sequence)]
        contrasts.append((seed, *(v["membership"]["strict"] for v in before), *retained,
                          retained[0]-retained[1], *(v["block4"]["right_exact"] for v in after)))
    return dict(overlap=overlap,
                responses=table("Seed|Arm|Step|Distinct|Mode|Symbol|Stop|Row|Row+exact|Key both|Flips|Order both|Flips", responses),
                transitions=table("Seed|Arm|Step|Kept|Lost|New|Answer loss|Train s|Elapsed s", transitions),
                copies=table("Seed|Arm|Exact|Symbol only|Stop only|Neither|Row hit|Exact|Row missed|Exact", copies),
                trajectory=table("Seed|Step|P fit|P row|P exact|P strict|S fit|S row|S exact|S strict", trajectory),
                selected=table("Seed|Arm|Fit|Retained|Sustained|Delayed|Replay|Kept|Fresh kept|Lost|New", selected),
                stages=table("Seed|Arm|Block|Key|Operation|Row|Mass|Trace|Symbol|Stop|Exact|Margin", stages),
                edits=table("Seed|Arm|Edit|Both|Flips|Symbols|Symbol flips|State|Route", edits),
                paths=table("Seed|Arm|Programs|Valid|First|Final|Both|Lost|Strict|Shift|Start|Native|Native strict", paths),
                controls=table("Seed|Arm|Distinct|Mode|Solver|Identity|Constant|Fixed|Blind|Shift", controls),
                rates=table("Seed|Arm|New|Setup|Split|Train|Probe|Save|Elapsed|Archive|New/s|Charged/s", rates),
                contrasts=table("Seed|P at 2304|S at 2304|P kept|S kept|P−S|P row+exact|S row+exact", contrasts))


if __name__ == "__main__":
    print("\n\n".join(report(load(), json.loads((ROOT/"value-overlap.json").read_bytes())).values()))
