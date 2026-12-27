"""Match packet and sequence readers after one or two composition blocks."""

from .reader_substeps_field_summary import table
from .reader_substeps_paired import ARCHES
from .reader_substeps_stalls import triggers
from .reader_substeps_trajectories import SEEDS, cohort, linked, locations, require, retained


def load(end=36864):
    return {a: cohort(a, "staged", end) for a in ARCHES}


def paired(arms, end=36864):
    require(end in (36864, 49152), "Wrong composition endpoint")
    require(set(arms) == set(ARCHES) and all(tuple(a) == SEEDS for a in arms.values()), "Missing pair")
    for seed in SEEDS:
        pair = [arms[a][seed] for a in ARCHES]
        for blocks in zip(*pair, strict=True):
            linked(*blocks)
        for arch, blocks in zip(ARCHES, pair, strict=True):
            require([b["rows"][-1]["step"] for b in blocks] == list(range(12288, end+1, 12288))
                    and all((b["design"]["seed"], b["design"]["arch"], b["design"]["schedule"])
                            == (seed, arch, "staged") for b in blocks), "Mismatched arm")
            yield seed, arch, blocks


def diagnosis(arms):
    """Keep familiar acquisition, native retention and single-read loss separate."""
    rows = []
    for seed, arch, blocks in paired(arms, 49152):
        first = blocks[0]["rows"][-1]["scores"]
        v_gate = all(10*first[p]["fields"]["26"]["change"]["retained"] >= 9*1152
                     for p in ("validation", "fresh"))
        panels = [b["rows"][-1]["scores"] for b in blocks[-2:]]
        points = [tuple(s[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                        for p in ("practice", "fresh")) for s in panels]
        strict = [s["fresh"]["fields"]["26"]["membership"]["strict"] for s in panels]
        rows.append((seed, arch, *points[0], *points[1], *triggers(points),
                     retained(panels[-1], "familiar"), retained(panels[-1], "omitted"),
                     v_gate, *strict, v_gate and max(strict) < 576))
    return table("Seed|Reader|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|Familiar gate|"
                 "BA gate|V gate|V 1|V 2|Lost V", rows)


def report(arms, end=36864):
    acquisition, retention, edits, paths, clocks, controls, layers = [], [], [], [], [], [], []
    for seed, arch, blocks in paired(arms, end):
        final = blocks[-1]
        key = seed, arch
        for row in final["rows"]:
            v = row["scores"]["fresh"]["fields"]["26"]
            q = v["stages"][-1]
            retention.append((*key, row["step"], f'{row["interval"]["C"]["mean"][0]:.3f}',
                              v["block4"]["right"], q["parts"]["symbol"], q["stop"], q["exact"],
                              q["strict"], v["change"]["retained"], v["change"]["lost"], v["change"]["gained"]))
        scores = final["rows"][-1]["scores"]
        fresh = scores["fresh"]
        for name in ("familiar", "omitted"):
            lead = *key, name
            family = fresh["native"]["cells"][name]
            last = family["stages"][-1]
            n = family["membership"]["n"]
            a, h = (locations(family, k) for k in ("native", "helper"))
            hit = [scores[p]["native"]["cells"][name]["stages"][-1]["exact"] for p in ("practice", "validation")]
            acquisition.append((*lead, *hit, last["exact"], last["strict"], family["change"]["retained"],
                                a["first"], a["second"], a["both"], a["exact_both"], h["first"], h["second"]))
            edits.append((*lead, *(last["edits"][e][k] for e in ("key", "first", "second", "order", "alternative")
                                   for k in ("both", "flips"))))
            tests = family["controls"]
            require(tests["solver"]["strict"] == n, "Incomplete solver")
            controls.append((*lead, last["common"]["distinct"], last["common"]["most_common"],
                             *(tests[c]["strict"] for c in ("solver", "constant", "blind", "identity", "shifted",
                                                            "first", "last", "fixed", "reversed"))))
            for j, b in enumerate(family["stages"], 1):
                layers.append((*lead, 2*j, *b["native"], *b["helper"], b["stop"], b["exact"],
                               f'{b["margin"]:.2f}', *(f'{b["edits"][k]["state"]:.1f}' for k in ("key", "order"))))
        for b in blocks[1:]:
            panel = b["rows"][-1]["scores"]["fresh"]
            bridge = panel["reuse"]["30"]
            free = bridge["free"]["omitted"]
            paths.append((*key, b["rows"][-1]["step"],
                          *(panel["fields"][p]["stages"][-1]["exact"] for p in ("26", "29", "30")),
                          panel["selection"]["conflict"]["membership"]["strict"],
                          free["first"], free["both"], free["membership"]["strict"],
                          bridge["shift"]["omitted"]["exact"], bridge["original"]["omitted"]["exact"]))
        times = [final[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
        times.extend((final["rows"][-1]["train_s"], sum(r["probe_s"] for r in final["rows"]), final["save_s"],
                      final["elapsed"], final["archive"]["seconds"],
                      sum(b["elapsed"]+b["archive"]["seconds"] for b in blocks)))
        clocks.append((*key, *(f"{v:.2f}" for v in times)))
    return dict(acquisition=table("Seed|Reader|Programs|Practice|Replay|Fresh|Strict|Kept|Row 1|Row 2|Both|Exact there|Trace 1|Trace 2", acquisition),
                edits=table("Seed|Reader|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips", edits),
                controls=table("Seed|Reader|Programs|Distinct|Mode|Solver|Constant|Blind|ID|Shift|First|Last|AB|Reverse", controls),
                layers=table("Seed|Reader|Programs|Block|Row 1|Row 2|Trace 1|Trace 2|Stop|Exact|Margin|Key distance|Order distance", layers),
                retention=table("Seed|Reader|Step|Loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New", retention),
                paths=table("Seed|Reader|Step|Value|Destination|Next key|Conflicts|First|Both|Strict|Shift|Start", paths),
                clocks=table("Seed|Reader|Setup|Restore|Replay|Split|Train|Probes|Save|Elapsed|Archive|Cumulative", clocks))


if __name__ == "__main__":
    print("\n\n".join(report(load()).values()))
