"""Compare stopped responses and full groups with and without two interventions."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_route_combined import PANELS, STEPS, combined, limits, require, schedule

COLORS = ("#374e68", "#007366", "#6e5897", "#ae491a")
TOTALS = ("base", "first_only", "key_only", "together")


def indexed(rows):
    jobs = tuple(schedule())
    expected = {(t, s, arm, p, q, r, m) for (t, s, arm), p, q, r, m in
                product(jobs, PANELS, ("repeat", "row"), ("BA", "AB"), ("exact", "strict"))}
    out = {}
    for r in rows:
        key = (int(r["step"]), int(r["seed"]), r["arm"], r["panel"], r["first"], r["program"], r["metric"])
        require(key in expected, "Unexpected row")
        expected.remove(key)
        v = {k: int(x) for k, x in r.items() if k not in ("step", "seed", "arm", "panel",
                                                          "first", "program", "metric")}
        lo, hi = combined(576, *(v[k] for k in TOTALS+("base_first", "base_key", "together_first",
                                                        "together_key")))
        ca, cb = v["together_negative_first"], v["together_negative_key"]
        ca_lo, ca_hi = limits(576, v["negative_first"], v["together"])
        cb_lo, cb_hi = limits(576, v["negative_key"], v["together"])
        require(ca_lo <= ca <= ca_hi and cb_lo <= cb <= cb_hi
                and (lo, hi) == (v["together_only_min"], v["together_only_max"])
                and v["excluded_min"] == max(0, lo-ca-cb)
                and v["excluded_max"] == min(hi, v["together"]-ca, v["together"]-cb),
                "Wrong overlap bounds")
        out[key] = v
    require(not expected, "Missing comparison")
    return out


def plot(rows, panel):
    grid = indexed(rows)
    require(panel in PANELS, "Unknown panel")
    title = "When does changing both steps help?"
    caption = panel.capitalize()+" tables · B followed by A · 576 starts per reading"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 890" width="1100" height="890" '
           'role="img" aria-labelledby="title description">',
           f'<title id="title">{title}</title>',
           f'<desc id="description">{caption}. Counts for all nine histories at two readings. '
           'The first panel highlights 7613 with changing row order.</desc>',
           '<rect width="1100" height="890" fill="#fff"/><g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=15, bold=False, color="#1c3245", align="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                   f'fill="{color}" text-anchor="{align}">{escape(str(value))}</text>')

    def box(x, y, w, h, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}"/>')

    text(28, 45, title, 32, True)
    text(28, 77, caption, 18)
    text(28, 118, "Reader 7613 with changing row order", 20, True)
    text(28, 146, "Borrowed read uses the first attention weights from BB. Supplied key restricts the next read to two records.", 16)
    for j, (m, label) in enumerate((("exact", "Original correct with stop"), ("strict", "All six views correct"))):
        left = 28+540*j
        text(left, 183, label, 18, True)
        for t, step in enumerate(STEPS):
            v = grid[step, 7613, "varying", panel, "repeat", "BA", m]
            x = left+144+185*t
            text(x, 210, f"{step:,} updates", 15)
            for k, (name, key, c) in enumerate(zip(("No change", "Borrowed read", "Supplied key", "Both"),
                                                     TOTALS, COLORS, strict=True)):
                y = 221+30*k
                if not t:
                    text(left, y+14, name, 14, True, c)
                box(x, y, 126, 16, "#e7edf0")
                box(x, y, 126*v[key]/576, 16, c)
                text(x+166, y+14, v[key], 15, True, c, "end")
    text(28, 385, "Complete B→A groups on every reader", 21, True)
    text(28, 415, "Range bounds groups passing with both changes and failing all five alternatives, including two wrong controls.", 16)
    for t, step in enumerate(STEPS):
        left = 283+410*t
        text(left+110, 453, f"{step:,} updates", 17, True, align="middle")
        for k, name in enumerate(("Base", "Read", "Key", "Both", "Range")):
            text(left+(-18, 46, 110, 174, 279)[k], 481, name, 15, True, (COLORS+("#1c3245",))[k], "middle")
    text(32, 481, "Reader", 15, True)
    text(110, 481, "Layout", 15, True)
    for i, (_, seed, arm) in enumerate(q for q in schedule() if q[0] == STEPS[0]):
        y = 511+i*32
        if arm == "varying" and seed == 7613:
            box(28, y-21, 1044, 31, "#d9efe9")
        elif not i % 2:
            box(28, y-21, 1044, 31, "#f2f6f9")
        text(32, y, seed, 15, True)
        text(110, y, arm.capitalize())
        for j, step in enumerate(STEPS):
            left = 283+410*j
            v = grid[step, seed, arm, panel, "repeat", "BA", "strict"]
            for k, name in enumerate(TOTALS):
                text(left-18+64*k, y, v[name], 15, True, COLORS[k], "middle")
            a, b = v["excluded_min"], v["excluded_max"]
            text(left+279, y, f"{a}–{b}" if a != b else a, 15, True, align="middle")
    text(28, 809, "The wrong controls borrow a shifted read with the correct key or use the borrowed read with a swapped key.", 16)
    text(28, 839, "A zero lower bound leaves the exact overlap unresolved when the upper bound is positive.", 16)
    text(28, 869, "Both changes together use a supplied key. The reader stays frozen throughout.", 16)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("panel", choices=PANELS)
    args = parser.parse_args()
    with args.source.open(encoding="utf-8", newline="") as f:
        sys.stdout.write(plot(csv.DictReader(f), args.panel))
