"""Partition field failures and match the first two stages by exposure."""

from sss.suites.ascii_school.reader_address import SEEDS
from .reader_substeps import SIZES, require
from .reader_substeps_field_summary import summaries, table
from .reader_substeps_paired import ARCHES
from .reader_substeps_trajectories import cohort, linked


def partition(panel, n, strict):
    """Cover all originals. The intersection must include both conflicts and ties."""
    def correct(prompt):
        field = panel["fields"][prompt]
        return field["membership"]["strict"] if strict else field["stages"][-1]["exact"]

    d, k = correct("29"), correct("30")
    selection = panel["selection"]
    require(sum(selection[t]["n"] for t in ("conflict", "coincide")) == n, "Wrong denominator")
    both = sum(selection[t]["membership"]["strict"] if strict else selection[t]["both"]
               for t in ("conflict", "coincide"))
    parts = (both, d-both, k-both, n-d-k+both)
    require(all(type(v) is int and v >= 0 for v in parts), "Inconsistent field intersection")
    return parts


def load():
    return {arch: cohort(arch, "staged", 24576) for arch in ARCHES}


def report(runs):
    require(set(runs) == set(ARCHES) and all(tuple(runs[a]) == SEEDS for a in ARCHES), "Missing cohort")
    comparisons, partitions, gates, changes, edits, controls, layers, costs = [], [], [], [], [], [], [], []
    bridges = []
    for seed in SEEDS:
        pair = [runs[a][seed] for a in ARCHES]
        for p, s in zip(*pair, strict=True):
            linked(p, s)
        contrasts = []
        for arch, (v, f) in zip(ARCHES, pair, strict=True):
            for block, step in ((v, 12288), (f, 24576)):
                cfg = block["design"]
                require((cfg["arch"], cfg["seed"], cfg["schedule"]) == (arch, seed, "staged")
                        and block["rows"][-1]["step"] == step, "Wrong comparison arm")
            require(f["design"]["parent"] == v["sha256"], "Wrong field parent")
            end = f["rows"][-1]["scores"]
            fresh = end["fresh"]
            for split, n in SIZES.items():
                panel = end[split]
                one, five = (partition(panel, n, strict) for strict in (False, True))
                require(five[0] <= one[0] and five[-1] >= one[-1], "Strict counts out of range")
                partitions.append((seed, arch, split, *one, *five))
            for split in ("validation", "fresh"):
                panel = end[split]
                conflict = panel["selection"]["conflict"]
                delta = conflict["change"]
                gates.append((seed, arch, split, conflict["n"], conflict["changed"], conflict["both"],
                              conflict["membership"]["strict"], delta["retained"], delta["lost"], delta["gained"]))
                for prompt in ("26", "29", "30"):
                    cell = panel["fields"][prompt]
                    q = cell["stages"][-1]
                    tests = cell["controls"]
                    controls.append((seed, arch, split, prompt, q["common"]["distinct"], q["common"]["most_common"],
                                     *(tests[k]["strict"] for k in ("solver", "blind", "constant", "identity", "shifted"))))
            contrasts.append(fresh["selection"]["conflict"]["membership"]["strict"])
            for prompt in ("26", "30"):
                modes = fresh["reuse"][prompt]
                free = modes["free"]["omitted"]
                bridges.append((seed, arch, prompt, free["first"], free["exact"], free["both"],
                                free["lost_after_first"], free["membership"]["strict"],
                                modes["shift"]["omitted"]["exact"], modes["original"]["omitted"]["exact"]))
            for prompt in ("26", "29", "30"):
                cell = fresh["fields"][prompt]
                last = cell["stages"][-1]
                gate = cell["block4"]
                changes.append((seed, arch, prompt, gate["right"], gate["right_exact"], gate["missed_exact"],
                                last["parts"]["symbol_only"], last["parts"]["stop_only"], last["parts"]["neither"]))
                for j, b in enumerate(cell["stages"], 1):
                    layers.append((seed, arch, prompt, 2*j, b["native"][0], b["helper"][0], f'{b["mass"][0]:.3f}',
                                   b["parts"]["symbol"], b["stop"], b["exact"], f'{b["margin"]:.2f}'))
                for name in ("key", "first", "order", "alternative"):
                    x, y = last["edits"][name], last["parts"]["pairs"][name]
                    edits.append((seed, arch, prompt, name, x["both"], x["flips"], y["symbol_both"],
                                  y["symbol_flips"], f'{x["state"]:.2f}', f'{y["route_l1"]:.3f}'))
            seconds = v["elapsed"]+f["elapsed"]
            archive = v["archive"]["seconds"]+f["archive"]["seconds"]
            kept = fresh["fields"]["26"]["change"]["retained"]
            start = v["rows"][0]["scores"]["fresh"]["fields"]["26"]["membership"]["strict"]
            require(start == 0, "Initial successes need separate intersection")
            costs.append((seed, arch, kept, f"{seconds:.2f}", f"{archive:.2f}", f"{kept/seconds:.3f}",
                          f"{kept/(seconds+archive):.3f}"))
        comparisons.append((seed, *contrasts, contrasts[0]-contrasts[1]))
    sequence = {seed: pair[1] for seed, pair in runs["sequence"].items()}
    return dict(contrast=table("Seed|Packet|Sequence|P−S", comparisons),
                bridges=table("Seed|Arm|Prompt|First|Final|Both|Lost|Strict|Shift|Start", bridges),
                partitions=table("Seed|Arm|Panel|Both|D only|K only|Neither|Strict both|D only|K only|Neither", partitions),
                gates=table("Seed|Arm|Panel|N|Flips|Both|Strict|Kept|Lost|New", gates),
                copies=table("Seed|Arm|Prompt|Right row|Exact there|Exact elsewhere|Symbol only|Stop only|Neither", changes),
                layers=table("Seed|Arm|Prompt|Block|Row|Trace|Mass|Symbol|Stop|Exact|Margin", layers),
                probes=table("Seed|Arm|Prompt|Edit|Both|Flips|Symbols|Symbol flips|State|Route", edits),
                controls=table("Seed|Arm|Panel|Prompt|Distinct|Mode|Solver|Blind|Constant|Identity|Shift", controls),
                costs=table("Seed|Arm|V kept|Elapsed|Archive|Kept/s|Charged/s", costs),
                **summaries(sequence))


def continuity_table(runs, records):
    from sss.records import digest

    rows = []
    expected = [f"{seed}-{arch}" for seed in SEEDS for arch in ARCHES]
    require(set(records) == set(expected), "Missing switch records")
    for seed in SEEDS:
        for arch in ARCHES:
            v, f = runs[arch][seed]
            rec = records[f"{seed}-{arch}"]
            require(rec["reports"] == [digest({k: val for k, val in run.items() if k != "archive"})
                                       for run in (v, f)] and set(rec["counts"]) == set(SIZES),
                    "Switch receipt mismatch")
            for split, n in SIZES.items():
                series = [x["scores"][split]["fields"]["26"] for x in v["rows"][-2:]+f["rows"]]
                c = rec["counts"][split]
                a, b, both, kept = (c[k] for k in ("before", "after", "shared", "sustained"))
                require(all(type(x) is int for x in (a, b, both, kept))
                        and a == series[1]["change"]["retained"] and b == series[-1]["change"]["retained"]
                        and max(0, a+b-n) <= both <= min(a, b)
                        and max(0, a-sum(x["change"]["lost"] for x in series[2:])) <= kept <= both
                        and kept <= min(x["change"]["retained"] for x in series[1:]),
                        "Impossible switch intersection")
                rows.append((seed, arch, split, a, b, both, kept, both-kept, a-both, b-both))
    return table("Seed|Arm|Panel|Before|After|Shared|All six|Recovered|Lost|Added", rows)


def switch_report(runs):
    import json
    from .reader_substeps_fields import ROOT

    return continuity_table(runs, json.loads((ROOT/"value-continuity.json").read_bytes()))


if __name__ == "__main__":
    runs = load()
    print("\n\n".join([*report(runs).values(), switch_report(runs)]))
