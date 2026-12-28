"""Show overlap between two-call and single-prompt answers, or retention since a chosen start."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_sustain_timeline import (
    ANCHORS, ARMS, CUT, HISTORIES, N, OFFSETS, SEEDS, SPLITS, nested, require,
)

LABELS = {"sham": "Discard", "target": "Target", "swap": "Swap"}
NAMES = {
    "path": "Two calls", "strict": "Two calls on six views",
    "b_returned": "First key and stop", "true_a": "Answer with supplied key",
    "both": "Both interfaces", "both_strict": "Both interfaces on six views",
    **{p: f"Combined {p}" for p in ("AA", "AB", "BA", "BB")},
    **{p+"_strict": f"Combined {p} on six views" for p in ("AA", "AB", "BA", "BB")},
}
PALETTE = ("#00685f", "#465fa5", "#c0541c")
OVERLAP = {"joint": ("path", "BA", "both"), "joint_strict": ("strict", "BA_strict", "both_strict")}


def checked(rows):
    grid = {}
    for r in rows:
        s, p, a = int(r["seed"]), r["panel"], r["arm"]
        h, t, m = int(r["anchor"]), int(r["offset"]), r["metric"]
        key = s, p, a, h, t
        cell = grid.setdefault(key, {})
        require(m in HISTORIES and m not in cell, "Duplicate or unexpected score")
        vals = {k: int(r[k]) for k in ("protected", "returned", "acquired", "missing", "never")}
        require(int(r["n"]) == N and int(r["elapsed"]) == t-h
                and min(vals.values()) >= 0 and sum(vals.values()) == N, "Invalid stack")
        correct = int(r["correct"])
        require(correct == vals["protected"]+vals["returned"]+vals["acquired"]
                and int(r["shared"]) == vals["protected"]+vals["returned"]
                and int(r["baseline"]) == int(r["shared"])+int(r["dropped"]), "Inconsistent score")
        cell[m] = dict(**vals, correct=correct, baseline=int(r["baseline"]))
    keys = {(s, p, a, h, t) for s, p, a, h, t in product(SEEDS, SPLITS, ARMS, ANCHORS, OFFSETS) if t >= h}
    require(grid.keys() == keys, "Incomplete grid")
    require(all(set(v) == set(HISTORIES) for v in grid.values()), "Missing history")
    for key in keys:
        s, p, a, h, t = key
        cell = grid[key]
        for col in ("correct", "protected"):
            nested({m: r[col] for m, r in cell.items()})
        for m, r in cell.items():
            initial = grid[s, p, a, h, h][m]["correct"]
            prior = OFFSETS[OFFSETS.index(t)-1] if t > h else h
            limit = grid[s, p, a, h, prior][m]["protected"]
            require(initial == r["baseline"] and r["correct"] == grid[s, p, a, 0, t][m]["correct"]
                    and r["protected"] <= limit and r["acquired"] <= N-initial
                    and r["protected"]+r["returned"] <= initial
                    and (t > h or r["protected"] == initial), "Inconsistent retention")
    return grid


def stack(cell, metric):
    if metric in OVERLAP:
        x, y, z = OVERLAP[metric]
        n = cell[z]["correct"]
        return n, (n, cell[x]["correct"]-n, cell[y]["correct"]-n)
    r = cell[metric]
    return r["correct"], (r["protected"], r["returned"], r["acquired"])


def chart(rows, panel, metric="joint", anchor=0):
    require(panel in SPLITS and anchor in ANCHORS and metric in (*OVERLAP, *HISTORIES), "Bad chart selector")
    grid = checked(rows)
    overlap = metric in OVERLAP
    if overlap:
        title = "Which starts worked both ways?" if metric == "joint" else "Which starts passed all six views both ways?"
        note = "Numbers count starts that passed both tests. The remaining colors show starts that passed only one."
        legend = ("Both tests passed", "Two calls only", "Combined BA only")
    else:
        title = NAMES[metric]
        note = "Numbers count all successes. The colors follow the same starts at every check since the first column."
        legend = ("Passed every check", "Back after a miss", "Missed at the start")
    body = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1300 1168" width="1300" height="1168" '
            'role="img" aria-labelledby="title desc">',
            f'<title id="title">{title} {panel.title()} panel</title>',
            f'<desc id="desc">{note} Each bar covers 96 starts. The first column is {anchor} updates '
            'after the original field lesson.</desc>',
            '<rect width="1300" height="1168" fill="#fcfcf9"/>',
            '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=15, bold=False, ink="#173344", align="start"):
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                    f'fill="{ink}" text-anchor="{align}">{escape(str(value))}</text>')

    def box(x, y, w, h, fill):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    text(32, 43, title, 29, True)
    text(1264, 40, f"{panel.title()} panel   /   96 starts per reader", 17, True, align="end")
    text(32, 77, note, 17)
    for i, label in enumerate(legend):
        box(32+i*400, 99, 23, 13, PALETTE[i])
        text(66+i*400, 112, label, 16)
    times = OFFSETS[OFFSETS.index(anchor):]
    pitch = 122 if anchor else 69
    xs = [164+pitch*j+pitch//2 for j in range(len(times))]
    if anchor:
        text(32, 153, "Updates since withdrawal at +3,072. The first reading includes the last reminder.", 17, True)
    else:
        text(32, 152, "Updates", 16, True)
        text(439, 152, "Since the first composition lesson", 16, True, align="middle")
        text(991, 152, "Since withdrawal at +3,072", 16, True, align="middle")
    for t, x in zip(times, xs, strict=True):
        label = t-CUT if t > CUT or anchor else t
        text(x, 179, f"+{label:,}" if label else "Start", 14, True, align="middle")
    for i, seed in enumerate(SEEDS):
        y0 = 194+293*i
        box(24, y0, 1252, 32, "#dcebe9")
        text(34, y0+22, f"Reader {seed}", 17, True)
        if not anchor:
            box(715, y0+32, 2, 259, "#b3c6c9")
        for j, a in enumerate(ARMS):
            bottom = y0+111+85*j
            text(34, bottom-21, LABELS[a], 17, a == "target")
            for t, x in zip(times, xs, strict=True):
                n, values = stack(grid[seed, panel, a, anchor, t], metric)
                text(x, bottom-60, n, 15, True, align="middle")
                detail = ", ".join(f"{k} {v}" for k, v in zip(legend, values, strict=True))
                body.append(f'<g><title>Reader {seed}, {LABELS[a]}, update +{t}. {detail}</title>')
                left = x-18
                box(left, bottom-54, 36, 54, "#e5e9ea")
                cursor = bottom
                for value, color in zip(values, PALETTE, strict=True):
                    height = value*54/N
                    cursor -= height
                    box(left, cursor, 36, height, color)
                body.append("</g>")
    text(32, 1101, "Target rehearses B keys and A values. Swap reverses the roles. Discard omits the extra gradient.", 16)
    text(32, 1132, "Light gray means neither test passed. Columns show observations at unequal time intervals."
         if overlap else "Light gray means incorrect at this reading. Misses between checks can go undetected.", 16)
    return "\n".join([*body, "</g></svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("panel", choices=SPLITS)
    parser.add_argument("--metric", choices=(*OVERLAP, *HISTORIES), default="joint")
    parser.add_argument("--anchor", type=int, choices=ANCHORS, default=0)
    args = parser.parse_args()
    with args.table.open(newline="", encoding="utf-8") as file:
        sys.stdout.write(chart(csv.DictReader(file), args.panel, args.metric, args.anchor))
