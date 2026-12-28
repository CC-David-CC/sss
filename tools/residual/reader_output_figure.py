"""Draw both readouts on each body without joining points or pooling seeds."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_output_contrasts import CELLS, N, PANELS, SEEDS, require


COLUMNS = (
    ("b_legal", "B legal", "#995126"),
    ("b_returned", "B correct", "#995126"),
    ("a_value", "A if given", "#476899"),
    ("direct_path", "Both", "#066961"),
    ("direct_group", "All views", "#066961"),
    ("restricted_path", "Keys only", "#585087"),
)
ORDER = ("PP", "PC", "CC", "CP")
NAMES = {"P": "Parent", "C": "Child"}


def checked(rows):
    data = {}
    expected = set(product(SEEDS, PANELS, CELLS))
    for row in rows:
        tag = int(row["seed"]), row["panel"], row["cell"]
        require(tag in expected and int(row["n"]) == N, "Unexpected row or duplicate")
        expected.remove(tag)
        counts = {name: int(row[name]) for name, _, _ in COLUMNS}
        first, second = counts["b_returned"], counts["a_value"]
        constrained = int(row["b_restricted"])
        require(all(0 <= c <= N for c in counts.values())
                and first <= counts["b_legal"] and first <= constrained <= N
                and constrained-first <= N-counts["b_legal"]
                and counts["direct_group"] <= counts["direct_path"] <= counts["restricted_path"],
                "Invalid control or grouped result")
        for left, full in ((first, counts["direct_path"]), (constrained, counts["restricted_path"])):
            require(max(0, left+second-N) <= full <= min(left, second), "Impossible overlap")
        data[tag] = counts
    require(not expected, "Missing observations")
    return data


def plot(rows, panel):
    require(panel in PANELS, "Unknown development panel")
    data = checked(rows)
    ink = "#163546"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="1130" viewBox="0 0 1150 1130" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Using the earlier output with the later reader</title>',
        '<desc id="desc">'+panel.capitalize()+' tables. Compare both outputs on each of two bodies for'
        ' three readers. Counts and bars cover the same 576 starts per row. The fourth column is'
        ' complete paths with free output. The final column restricts B to legal keys.</desc>',
        '<rect width="1150" height="1130" fill="#fafcfb"/><g font-family="DejaVu Sans,sans-serif">',
    ]

    def text(x, y, label, size=16, bold=False, color=ink, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(label))}</text>')

    def box(x, y, w, h, fill):
        svg.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" fill="{fill}"/>')

    text(30, 48, "Can the earlier output restore the handoff?", 33, True)
    text(30, 84, panel.capitalize()+" development tables   /   B → A   /   576 starts per reader", 20, True)
    text(30, 119, "The parent learned individual fields. The child had 3,072 more updates on composition.", 18)
    text(30, 147, "Each body stays fixed for two rows. Only the final scoring weights change.", 18)
    for i, seed in enumerate(SEEDS):
        top = 175+i*265
        box(28, top, 1094, 2, "#95aaaf")
        text(30, top+33, "Reader "+str(seed), 21, True)
        delta = data[seed, panel, "CP"]["direct_path"]-data[seed, panel, "CC"]["direct_path"]
        unit = "path" if abs(delta) == 1 else "paths"
        text(1120, top+33, f"Earlier output on the child    {delta:+d} complete {unit}", 18, True, "#066961", "end")
        text(79, top+67, "Body", 16, True)
        text(174, top+67, "Output", 16, True)
        for j, (_, title, color) in enumerate(COLUMNS):
            text(337+141*j, top+67, title, 16, True, color, "middle")
        for k, cell in enumerate(ORDER):
            y = top+99+40*k+(12 if k >= 2 else 0)
            if k == 2:
                box(30, y-31, 1090, 1, "#c4d3d0")
            text(30, y, cell, 16, True)
            text(79, y, NAMES[cell[0]])
            text(174, y, NAMES[cell[1]], 16, cell[0] != cell[1])
            for j, (field, _, color) in enumerate(COLUMNS):
                value = data[seed, panel, cell][field]
                x = 278+141*j
                box(x, y-10, 77, 9, "#e0e9e7")
                box(x, y-10, value*77/N, 9, color)
                text(x+119, y, value, 17, True, color, "end")
    box(28, 965, 1094, 2, "#95aaaf")
    text(30, 1001, "B legal counts any legal key. B correct requires the right key and a stop. A if given supplies that key.", 17)
    text(30, 1033, "Both requires both calls and stops. All views also requires all five edits. Both use free output.", 17)
    text(30, 1065, "Keys only counts complete paths when B must choose among twelve keys. A always answers freely.", 17)
    text(30, 1098, "All rows use an external caller. These are paired comparisons on the same starting keys.", 17)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("counts", type=Path)
    parser.add_argument("panel", choices=PANELS)
    args = parser.parse_args()
    with args.counts.open(encoding="utf-8", newline="") as fp:
        sys.stdout.write(plot(csv.DictReader(fp), args.panel))
