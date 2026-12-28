"""Separate a usable first answer from the second response at the true key."""

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

from sss.suites.ascii_school.reader_key_rank import (
    POSITIONS, SEEDS, STEPS, readings, require,
)
from .reader_key_tables import tables
from .reader_key_verify import ARMS, EVENTS, N, PANELS, PROGRAMS
from .reader_substeps_lag_loss import csv_bytes

ROOT = Path("docs/residual/reader-transfer/paired/substeps")
PARTS = ("both", "first_only", "second_only", "neither")
COLORS = ("#006962", "#46659b", "#c07021", "#d7dbdf")


def partition(first, second, both):
    """Whenever the first call succeeds, the caller uses exactly the true key."""
    counts = (both, first-both, second-both, N-first-second+both)
    require(all(type(n) is int and 0 <= n <= N for n in counts), "Impossible call overlap")
    return dict(zip(PARTS, counts, strict=True))


def components(program):
    arms = program["arms"]

    def overlap(a, b, event):
        if ARMS.index(a) > ARMS.index(b):
            a, b = b, a
        return program["changes"][a+"_to_"+b][event]["kept"]

    for event, field in EVENTS.items():
        for pos in POSITIONS:
            full = pos+"_full"
            require(overlap(full, pos+"_keys", event) == arms[full][field],
                    "A correct full call was lost under restriction")
        require(overlap("self_keys", "toggled", event) == 0,
                "The same start passed opposite handoffs")
        for mode in ARMS:
            if mode != "true":
                require(overlap(mode, "true", event) == arms[mode][field],
                        "Complete path failed under true handoff")

    second = arms["true"]["both"]
    for mode in ARMS:
        if mode in ("true", "swap"):
            continue
        row = arms[mode]
        cells = partition(row["first"], second, row["both"])
        yield dict(arm=mode, first=row["first"], second_at_true=second, **cells,
                   original_lost_on_edits=row["both"]-row["path_strict"],
                   complete_group=row["path_strict"])


def breakdown(summary):
    rows = []
    for item in summary["readers"]:
        for panel in PANELS:
            scores = item["scores"][panel]
            for name in PROGRAMS:
                for group in components(scores["programs"][name]):
                    rows.append(dict(seed=item["seed"], step=item["step"],
                                     panel=panel, program=name, **group))
    return rows


def figure(rows):
    cells = {}
    for r in rows:
        if (r["program"], r["arm"]) != ("BA", "self_keys"):
            continue
        k = r["panel"], r["seed"], r["step"]
        require(k not in cells and k[0] in PANELS and k[1] in SEEDS and k[2] in STEPS,
                "Unexpected figure cell")
        counts = partition(r["first"], r["second_at_true"], r["both"])
        require(all(r[name] == n for name, n in counts.items())
                and 0 <= r["complete_group"] <= r["both"]
                and r["original_lost_on_edits"] == r["both"]-r["complete_group"],
                "Inconsistent figure counts")
        cells[k] = r
    require(len(cells) == 12, "Need every panel, seed and checkpoint")
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 790" role="img" aria-labelledby="title desc">',
        '<title id="title">Which of the two calls worked?</title>',
        '<desc id="desc">Each bar partitions 576 original starts by the two stopped answers. '
        'B must return the right key among twelve. A receives the true key independently. '
        'Both is the number of successful paths. All views also requires the five edits.</desc>',
        '<rect width="1100" height="790" fill="#fbfcfb"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#183144">',
    ]

    def label(x, y, s, size=15, weight=400, side="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{side}">{escape(str(s))}</text>')

    label(28, 43, "Which of the two calls worked?", 29, 700)
    label(28, 75, "B chooses among twelve keys. We also check A independently at the true key. Both calls must stop.", 17)
    titles = ("Both", "B only", "A only", "Neither")
    for i, name in enumerate(titles):
        x = 28+155*i
        svg.append(f'<rect x="{x}" y="100" width="16" height="16" fill="{COLORS[i]}"/>')
        label(x+23, 114, name, 16, 600)
    for j, panel in enumerate(("fresh", "validation")):
        top = 160+277*j
        label(28, top, panel.capitalize(), 19, 700)
        label(195, top, "Step", 14, 500, "end")
        label(211, top, "576 starts", 14, 500)
        for c, name in enumerate((*titles, "All views")):
            label(725+c*87, top, name, 14, 600, "end")
        for i, seed in enumerate(SEEDS):
            y = top+35+i*79
            label(28, y, seed, 16, 700)
            for index, step in enumerate(STEPS):
                r = cells[panel, seed, step]
                v = y+index*31
                label(195, v, f"{step:,}", side="end")
                x = 211
                for c, part in enumerate(PARTS):
                    n = r[part]
                    svg.append(f'<rect x="{x}" y="{v-14}" width="{n*.75}" height="16" fill="{COLORS[c]}"/>')
                    x += n*.75
                    label(725+c*87, v, n, 15, 600 if n else 400, "end")
                label(1073, v, r["complete_group"], 15, 700, "end")
            svg.append(f'<path d="M28 {y+46}H1073" stroke="#ccd6d9"/>')
    label(28, 727, "At 49,152 updates practice switched from single reads to two-operation answers. BA stayed out of practice.", 16)
    label(28, 757, "Only starts where both calls pass complete the original path. All views also requires success on each of five edits.", 16)
    return "\n".join([*svg, "</g>", "</svg>", ""])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    summary = json.loads((args.folder/"summary.json").read_bytes())
    tables(summary, readings(ROOT))
    rows = breakdown(summary)
    require(len(rows) == 384, "Missing caller")
    for name, data in (("components.csv", csv_bytes(rows)), ("components.svg", figure(rows).encode())):
        path = args.folder/name
        if args.write:
            with path.open("xb") as f:
                f.write(data)
        require(path.read_bytes() == data, "Changed "+name)
    print("Verified", len(rows), "component rows and 12 bars")


if __name__ == "__main__":
    main()
