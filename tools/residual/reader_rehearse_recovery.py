"""Distinguish continuous retention from replacement and recovery after the final reminder."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from sss.suites.ascii_school.reader_key_rank import require
from .reader_rehearse_curves import ARMLABEL, INK, count
from .reader_rehearse_timeline import ANCHORS, ARMS, CUT, END, HISTORIES, N, SEEDS, SPLITS, TIMES, nested
from .reader_sustain_figure import stack

NAMES = {
    "b_returned": "B returns the key", "true_a": "A with the correct key", "path": "Two calls",
    "strict": "Two calls on all six views", "BA": "One prompt", "BA_strict": "One prompt on all six views",
}
WINDOW = TIMES[TIMES.index(CUT):]
COLORS = ("#006556", "#a34c15", "#4861af")
BINS = ("protected", "returned", "acquired", "missing", "never")
TRANSITIONS = ("kept", "lost", "gained", "first_pass", "first_loss")


def history(rows):
    """Check every reading and both time origins before selecting the withdrawal window."""
    grid = {}
    for r in rows:
        s, arm, p, m = count(r, "seed", max(SEEDS)), r["arm"], r["panel"], r["metric"]
        h, t = (count(r, k, END) for k in ("anchor", "offset"))
        cell = grid.setdefault((s, arm, p, h, t), {})
        require(m in HISTORIES and m not in cell and count(r, "n", N) == N
                and count(r, "elapsed", END) == t-h, "Invalid withdrawal row")
        names = ("baseline", "correct", "shared", "dropped", *BINS)
        if t == h:
            require(all(r[k] in ("", None) for k in TRANSITIONS), "Unexpected earlier point")
        else:
            names += TRANSITIONS
        value = cell[m] = {k: count(r, k, N) for k in names}
        require(sum(value[k] for k in BINS) == N
                and value["protected"] + value["returned"] == value["shared"]
                and value["shared"] + value["acquired"] == value["correct"]
                and value["shared"] + value["dropped"] == value["baseline"], "Unmatched stack")
    keys = ((s, a, p, h, t) for s, a, p, h, t in product(SEEDS, ARMS, SPLITS, ANCHORS, TIMES) if t >= h)
    require(grid.keys() == set(keys) and all(v.keys() == set(HISTORIES) for v in grid.values()),
            "Incomplete withdrawal histories")
    for (s, a, p, h, t), cell in grid.items():
        for k in ("correct", "protected", "shared") + (("kept",) if t > h else ()):
            nested({m: v[k] for m, v in cell.items()})
        for m, v in cell.items():
            n = v["correct"]
            long = grid[s, a, p, 0, t][m]
            require(n == long["correct"] and v["baseline"] == grid[s, a, p, h, h][m]["correct"]
                    and v["acquired"] <= N-v["baseline"], "Mismatched time origins")
            if t == h:
                require(v["protected"] == n and v["never"] == N-n, "Missing initial count")
                continue
            prev = grid[s, a, p, h, TIMES[TIMES.index(t)-1]][m]
            require(all(v[k] == long[k] for k in ("kept", "lost", "gained"))
                    and v["kept"] + v["lost"] == prev["correct"]
                    and v["kept"] + v["gained"] == n
                    and v["gained"] <= N-prev["correct"]
                    and v["first_loss"] == prev["protected"] - v["protected"] <= v["lost"]
                    and v["first_pass"] == prev["never"] - v["never"] <= v["gained"]
                    and v["protected"] <= v["kept"], "Inconsistent changes between readings")
    return grid


def chart(rows, panel, metric):
    require(panel in SPLITS and metric in NAMES, "Invalid chart")
    cells = history(rows)
    legend = ("Right throughout", "Back after a miss", "Wrong at withdrawal")
    title = NAMES[metric]+" after reminders end"
    body = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 1056" width="1260" height="1056" '
            'role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)} on the {panel} panel</title>',
            '<desc id="desc">Each row follows one reader across nine readings. The top number is the correct '
            'count out of 96. The bottom number counts only starts correct at every reading since withdrawal.</desc>',
            '<rect width="1260" height="1056" fill="#f8f9f8"/>',
            '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=16, bold=False, color=INK, align="start"):
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                    f'fill="{color}" text-anchor="{align}">{escape(str(value))}</text>')

    def box(x, y, w, h, color):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    text(28, 42, title, 27, True)
    text(1232, 42, panel.title()+" panel   /   96 starts", 17, True, align="end")
    text(28, 76, "The top count is correct now. The lower count has stayed correct at every check since the last reminder.", 17)
    for j, label in enumerate((*legend, "Wrong now")):
        x = 31+306*j
        box(x, 98, 19, 16, (*COLORS, "#dfe6ea")[j])
        text(x+31, 112, label, 17, True)
    text(28, 156, "Updates elapsed", 16, True)
    xs = [273+113*j for j in range(len(WINDOW))]
    for x, t in zip(xs, WINDOW, strict=True):
        text(x, 156, f"{t-CUT:,}", 17, True, align="middle")
    for i, s in enumerate(SEEDS):
        y = 174+262*i
        box(24, y, 1210, 29, "#dcebe9")
        text(33, y+21, f"Reader {s}", 17, True)
        for j, arm in enumerate(ARMS):
            top = y+54+77*j
            text(34, top+15, ARMLABEL[arm], 16, True)
            text(188, top-3, "Now", 14, True, align="end")
            text(188, top+43, "All checks", 14, True, COLORS[0], "end")
            for x, t in zip(xs, WINDOW, strict=True):
                n, vals = stack(cells[s, arm, panel, CUT, t], metric)
                detail = ", ".join(f"{k} {v}" for k, v in zip(legend, vals, strict=True))
                body.append(f'<g><title>{s} {ARMLABEL[arm]} after {t-CUT:,} updates. {detail}</title>')
                box(x-48, top+3, 96, 21, "#dfe6ea")
                left = x-48
                for k, amount in enumerate(vals):
                    box(left, top+3, amount, 21, COLORS[k])
                    left += amount
                text(x, top-3, n, 17, True, align="middle")
                text(x, top+43, vals[0], 16, True, COLORS[0], "middle")
                body.append("</g>")
    box(24, 964, 1210, 1, "#c4d1d6")
    text(28, 996, "Column zero follows the last reminder at +24,576. The intervals between checks vary across the chart.", 17)
    text(28, 1028, "All three groups continued combined practice. A miss and recovery between two readings would be invisible.", 17)
    return "\n".join([*body, "</g></svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    cli.add_argument("panel", choices=SPLITS)
    cli.add_argument("metric", choices=NAMES)
    args = cli.parse_args()
    with args.table.open(encoding="utf-8", newline="") as file:
        sys.stdout.write(chart(csv.DictReader(file), args.panel, args.metric))
