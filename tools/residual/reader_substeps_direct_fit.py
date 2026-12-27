"""Where do two reads stall after identical batches of composition practice?"""

import argparse
from math import fsum, isfinite

from .reader_substeps_control_pairs import NEGATIVES
from .reader_substeps_curricula import ARCHES, SEEDS, cohort, compare, require, table
from .reader_substeps_field_switch import symbols
from .reader_substeps_stalls import triggers
from .reader_substeps_summary import read
from .reader_substeps_trajectories import retained


def windows_of(block, width):
    """Compute per-update means from intervals of different lengths, including partial epochs."""
    require(width in (3072, 12288), "Unknown comparison interval")
    start = block["design"]["start"]
    end = start+12288
    previous, items, windows = start, [], []
    for i, row in enumerate(block["rows"]):
        n = row["step"]-previous
        if not row["step"]:
            require(i == previous == 0 and not row["interval"], "Not an initialization")
            continue
        require(n > 0 and set(row["interval"]) == {"C"}, "Not a pure composition block")
        record = row["interval"]["C"]
        means = record["mean"]
        require(record["count"] == n and len(means) == 14 and all(isfinite(v) for v in means),
                "Changed update count or metrics")
        items.append((n, means))
        previous = row["step"]
        boundary = start+(len(windows)+1)*width
        require(previous <= boundary, "Interval crosses a window")
        if previous == boundary:
            windows.append(tuple(fsum(n*v[k] for n, v in items)/width for k in range(14)))
            items.clear()
    require(previous == end and not items, "Partial composition block")
    return windows


def block_means(block):
    # reader_ordered.update returns answer, helper, norm, answer overlap,
    # two shifted location overlaps, joint overlap, repeat, then six native costs.
    return windows_of(block, 12288)[0]


def edit_response(stage):
    """Positive contrast means the key edit moved preference toward its new answer."""
    key, order = (stage["edits"][k] for k in ("key", "order"))
    distances = tuple(edit[k] for edit in (key, order) for k in ("state", "logits"))
    require(all(isfinite(x) and x >= 0 for x in distances)
            and all(isfinite(key[k]) for k in ("before", "after")), "Invalid edit measurement")
    return (*distances, key["before"]-key["after"])


def diagnosis(staged, direct, arch):
    """The first and last direct endpoints match the two final staged C boundaries."""
    tables = compare(staged, direct, arch, "direct", 49152, "composition")
    flags, losses, changes, evidence = [], [], [], []
    depth, checks, retention = [], [], []
    for seed in SEEDS:
        reference = {}
        for name, history in (("staged", staged[seed]), ("direct", direct[seed])):
            pair = history[-2:]
            points = []
            singles = []
            for i, block in enumerate(pair, start=1):
                avg = block_means(block)
                # These quantities are properties of the training examples alone.
                exposures = avg[3:8]
                if name == "staged":
                    reference[i] = exposures
                else:
                    require(all(abs(a-b) < 1e-6 for a, b in zip(exposures, reference[i], strict=True)),
                            "Mismatched batch overlaps")
                row = block["rows"][-1]
                panels = row["scores"]
                singles.append(read(row, "fresh")["membership"]["strict"])
                point = tuple(panels[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                              for p in ("practice", "fresh"))
                points.append(point)
                losses.append((seed, name, i*12288, row["step"],
                               *(f"{avg[k]:.4f}" for k in (0, 1, 8, 10, 9, 11, 2))))
                for family in ("familiar", "omitted"):
                    cell = panels["fresh"]["native"]["cells"][family]
                    score = cell["stages"][-1]
                    evidence.append((seed, name, i*12288, family, symbols(score, cell["membership"]["n"]),
                                     score["stop"], score["common"]["distinct"], score["common"]["most_common"],
                                     score["edits"]["key"]["both"], score["edits"]["order"]["both"],
                                     score["edits"]["alternative"]["both"], f'{score["loss"]:.4f}'))
                    if i == 2:
                        checks.append((seed, name, family,
                                       *(cell["controls"][k]["strict"] for k in ("solver", *NEGATIVES))))
                        for layer, stage in zip((2, 4, 6, 8), cell["stages"], strict=True):
                            depth.append((seed, name, family, layer, *stage["native"], *stage["helper"],
                                          *(f"{v:.3f}" for v in stage["mass"]), stage["exact"],
                                          f'{stage["margin"]:.3f}', *(f"{v:.4g}" for v in edit_response(stage))))
            flags.append((seed, name, *points[0], *points[1], *triggers(points),
                          retained(panels, "familiar"), retained(panels, "omitted")))
            initial = history[0]["rows"][-1]
            prior = [read(initial, s)["change"]["retained"] for s in ("validation", "fresh")]
            learned = name == "staged" and min(prior)*10 >= 9*1152
            # Direct had no isolated V block. Do not infer forgetting from low scores alone.
            lost = max(singles)*2 < 1152 if learned else "—"
            seconds = fsum(b["elapsed"]+b["archive"]["seconds"] for b in history)
            kept = [panels["fresh"]["native"]["cells"][k]["change"]["retained"]
                    for k in ("familiar", "omitted")]
            retention.append((seed, name, *prior, *singles, lost, f"{seconds:.2f}",
                              *(f"{n/seconds:.5f}" for n in kept)))
        for panel in ("validation", "fresh"):
            for family in ("familiar", "omitted"):
                kept = [runs[seed][-1]["rows"][-1]["scores"][panel]["native"]["cells"][family]
                        ["change"]["retained"] for runs in (staged, direct)]
                changes.append((seed, panel, family, *kept, kept[0]-kept[1]))
    return dict(
        gates=table("Seed|Schedule|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|"
                    "Familiar gate|BA gate", flags),
        losses=table("Seed|Schedule|C updates|Total|Answer|Helper|First|Shift 1|Second|Shift 2|Norm", losses),
        evidence=table("Seed|Schedule|C updates|Family|Symbol|Stop|Distinct|Mode|Key|Order|Alt|NLL", evidence),
        overlap=table("Seed|Panel|Family|Staged kept|Direct kept|Difference", changes),
        retention=table("Seed|Schedule|Initial replay kept|Fresh kept|V strict 1|V strict 2|Lost V|"
                        "Run + relay s|Familiar kept/s|BA kept/s", retention),
        checks=table("Seed|Schedule|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse", checks),
        depth=table("Seed|Schedule|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Mass 1|Mass 2|Exact|"
                    "Margin|Key state|Logits|Order state|Logits|Key contrast", depth),
        **{k: tables[k] for k in ("budget", "native", "causal", "paths")})


def report(arch):
    return diagnosis(cohort(arch, "staged", 49152), cohort(arch, "direct", 24576), arch)


def chart(arch):
    staged = cohort(arch, "staged", 49152)
    direct = cohort(arch, "direct", 24576)
    diagnosis(staged, direct, arch)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="680" viewBox="0 0 1240 680"'
           ' role="img" aria-labelledby="title desc">',
           f'<title id="title">{arch.title()} readers on matched composition batches</title>',
           '<desc id="desc">Top row shows training loss on the answer and stop. Bottom row shows '
           'negative log probability of the second row at block six. Lower is better.</desc>',
           '<rect width="100%" height="100%" fill="#fffdf9"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#183246">']

    def label(x, y, text, size=14, anchor="start", weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}">{text}</text>')

    label(36, 42, f"{arch.title()} readers on identical two-read batches", 28, weight=700)
    label(36, 76, "Mean training loss in nats over each 3,072-update interval. Lower is better.", 17)
    colors = ("#00665f", "#b4450b")
    for i, (x, name) in enumerate(((36, "Staged after 24,576 earlier updates"), (480, "Direct from scratch"))):
        out.append(f'<path d="M{x} 106h44" stroke="{colors[i]}" stroke-width="3" '
                   f'stroke-dasharray="{("none", "7 4")[i]}"/>')
        label(x+56, 111, name, 16, weight=700)
    for col, seed in enumerate(SEEDS):
        x = 80+400*col
        series = [[v for b in arm[seed][-2:] for v in windows_of(b, 3072)] for arm in (staged, direct)]
        for row, (metric, high, title) in enumerate(((0, 1.6, "Answer and stop"), (9, 3., "Second location"))):
            top = 177+245*row
            label(x, top-18, f"{seed}   /   {title}", 17, weight=700)
            for tick in range(5):
                y = top+156-39*tick
                out.append(f'<path d="M{x} {y}h308" stroke="#cbd8dd"/>')
                label(x-12, y+5, f"{high*tick/4:g}", 13, "end")
            for j in (0, 2, 4, 7):
                label(x+44*j, top+181, f"{3072*(j+1):,}", 13, "middle")
            for i, curve in enumerate(series):
                require(len(curve) == 8 and all(0 <= r[metric] <= high for r in curve), "Loss out of range")
                coords = [(x+44*j, top+156*(1-v[metric]/high)) for j, v in enumerate(curve)]
                points = " ".join(f"{a},{b:.2f}" for a, b in coords)
                out.append(f'<polyline points="{points}" stroke="{colors[i]}" stroke-width="2.8" '
                           f'stroke-dasharray="{("none", "7 4")[i]}" fill="none"/>')
                for a, b in coords:
                    out.append(f'<circle cx="{a}" cy="{b:.2f}" r="{5-2*i}" fill="{colors[i]}"/>')
    label(36, 647, "Composition updates at interval end. The staged readers also practiced single reads and field choice.", 16)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arch", choices=ARCHES)
    p.add_argument("--svg", action="store_true")
    args = p.parse_args()
    if args.svg:
        print(chart(args.arch), end="")
    else:
        print("\n\n".join(report(args.arch).values()))
