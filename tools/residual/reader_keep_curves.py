"""Separate current scores from uninterrupted success for the same nine reader forks."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from sss.suites.ascii_school.reader_key_rank import require
from .reader_keep_effects import AFTER, CUT, N, SEEDS, SPLITS
from .reader_rehearse_curves import INK, count
from .reader_rehearse_timeline import ARMS, HISTORIES, START
from .reader_sustain_timeline import nested

METRICS = {
    "path": ("Two calls", "original"),
    "strict": ("Two calls", "all six views"),
    "BA": ("One prompt", "original"),
    "BA_strict": ("One prompt", "all six views"),
    "b_returned": ("B returns a key", "original"),
    "true_a": ("A gets the correct key", "original"),
}
SIDES = ("discard", "keep")
LABEL = dict(target="Target", swap="Swap", sham="Sham")
COLORS = ("#9d411c", "#006a68")
PARTS = ("net", "continuous", "returned", "added")


def values(r, side, initial):
    x, held, back, new = (count(r, side+end, N)
                          for end in ("", "_continuous", "_returned", "_added"))
    require(held+back <= initial and new <= N-initial and x == held+back+new,
            "Invalid decomposition")
    return x, held, back, new


def records(stream):
    reader = csv.DictReader(stream)
    names = reader.fieldnames
    require(names and len(names) == len(set(names)) and all(names), "Missing or repeated heading")
    for r in reader:
        require(None not in r and None not in r.values(), "Bad column count")
        yield r


def paths(rows):
    """Check the full progress table before drawing any one subset."""
    require(AFTER == (0, 1, 8, 16, 32, 128, 512, 1536, 3072), "Changed observation times")
    data = {}
    for r in rows:
        seed, t = count(r, "seed", max(SEEDS)), count(r, "elapsed", AFTER[-1])
        k = seed, r["arm"], r["panel"], r["metric"], t
        require(k not in data and count(r, "n", N) == N
                and count(r, "step", START+CUT+AFTER[-1]) == START+CUT+t, "Different reading")
        initial = count(r, "initial", N)
        a, b = (values(r, side, initial) for side in SIDES)
        require(k[1] != "sham" or a == b, "Changed Sham")
        require(all(str(r[name]) == str(y-x) for name, x, y in zip(PARTS, a, b, strict=True)),
                "Different paired effect")
        data[k] = initial, a, b
    require(data.keys() == set(product(SEEDS, ARMS, SPLITS, HISTORIES, AFTER)), "Incomplete table")
    for s, a, p in product(SEEDS, ARMS, SPLITS):
        for t in AFTER:
            for side in (1, 2):
                for j in (0, 1):
                    nested({m: data[s, a, p, m, t][side][j] for m in HISTORIES})
        for m in HISTORIES:
            initial = data[s, a, p, m, 0][0]
            start = (initial, initial, 0, 0)
            require(data[s, a, p, m, 0][1:] == (start, start), "Different fork")
            previous = (initial, initial)
            for t in AFTER:
                base, left, right = data[s, a, p, m, t]
                require(base == initial and all(v[1]+v[2] <= initial and v[1] <= n
                        and v[2] <= initial-n for v, n in zip((left, right), previous, strict=True)),
                        "Changed starting set or impossible return")
                previous = (left[1], right[1])
    return data


def delta(n):
    return f"{n:+d}" if n else "0"


def chart(rows, metric, panel):
    require(metric in METRICS and panel in SPLITS, "Unknown chart")
    table = paths(rows)
    name, test = METRICS[metric]
    title = "Does continuing reminders protect the same answers?"
    subtitle = f"{name}   /   {test}   /   {panel.title()}"
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1276" viewBox="0 0 1440 1276" '
            'role="img" aria-labelledby="title desc">',
            f'<title id="title">{title} {subtitle}</title>',
            '<desc id="desc">Nine matched forks. Each upper plot counts answers correct now. Each lower '
            'plot counts starts correct at every observation from the fork. Both have a maximum of 96. '
            'The lines connect unevenly timed observations at equal spacing.</desc>',
            '<rect width="1440" height="1276" fill="#f4f7f6"/>',
            '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, value, size=16, bold=False, color=INK, align="start"):
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
                    f'font-weight="{700 if bold else 400}" fill="{color}">{escape(str(value))}</text>')

    def box(x, y, w, h, fill, radius=0):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>')

    def mark(j, x, y):
        if j:
            box(x-3, y-3, 6, 6, COLORS[1])
        else:
            body.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="{COLORS[0]}" stroke-width="2"/>')

    label(30, 44, title, 28, True)
    label(1406, 43, subtitle, 17, True, "#406071", "end")
    label(30, 80, "Now counts successes at this check. Held requires a pass at the fork and every check since. Each plot has 96 starts.", 18)
    for j, text in enumerate(("Discard", "Keep")):
        x = 41+j*144
        mark(j, x, 116)
        label(x+16, 122, text, 17, True, COLORS[j])
    label(318, 122, "Updates since step 73,728. Readings have equal spacing on the page and unequal gaps in time.", 17)
    label(30, 157, "Same reader and batches within each card", 16, True)
    label(1406, 157, "Values at right show the two scores at +3,072", 16, True, "#406071", "end")

    for idx, (arm, seed) in enumerate(product(("target", "swap", "sham"), SEEDS)):
        left, top = 28+466*(idx % 3), 174+321*(idx // 3)
        rows = [table[seed, arm, panel, metric, t] for t in AFTER]
        box(left, top, 452, 309, "#ffffff", 9)
        label(left+16, top+27, f"{LABEL[arm]}   /   {seed}", 18, True)
        label(left+435, top+27, f"Fork   {rows[0][0]} / 96", 16, True, "#406071", "end")
        xs = [left+81+37*i for i in range(len(AFTER))]
        for j, field in enumerate(("Now", "Held")):
            base = top+125+103*j
            label(left+12, base-33, field, 15, True)
            for n in (0, 48, 96):
                y = base-76*n//96
                box(xs[0], y, xs[-1]-xs[0], 1, "#c9d6dd")
                if n != 48:
                    label(left+66, y+5, n, 14, False, "#416273", "end")
            for side, color in enumerate(COLORS):
                values = [r[side+1][j] for r in rows]
                ys = [round(base-v*76/N, 2) for v in values]
                points = " ".join(f"{x},{y}" for x, y in zip(xs, ys, strict=True))
                dash = "5 4" if side else "none"
                body.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.3" '
                            f'stroke-dasharray="{dash}" points="{points}"/>')
                for t, x, y, v in zip(AFTER, xs, ys, values, strict=True):
                    body.append(f'<g><title>{seed} {LABEL[arm]}, {field}, {SIDES[side]}, +{t:,}. {v}/96</title>')
                    mark(side, x, y)
                    body.append("</g>")
                y = base-51+side*26
                mark(side, left+401, y)
                label(left+437, y+6, values[-1], 16, True, color, "end")
        for x, t in zip(xs, AFTER, strict=True):
            label(x, top+253, t, 13, t in (128, 1536, 3072), INK, "middle")
        box(left+11, top+266, 430, 34, "#edf3f5", 5)
        _, before, after = rows[-1]
        for k, (label_text, a, b) in enumerate(zip(("Net", "Held", "Back", "New"), before, after, strict=True)):
            label(left+23+105*k, top+289, f"{label_text} {delta(b-a)}", 15, k == 0)
    box(30, 1146, 1376, 2, "#c8d6dd")
    label(30, 1180, "At +3,072 each net change is Keep minus Discard. Held, Back and New split this difference into three parts.", 17)
    label(30, 1215, "Back passed at the fork and again after a miss. New missed at the fork. These are counts of starts correct now.", 17)
    label(30, 1250, "Sham discards both times. A square inside a circle means equal scores. Changes between checks are unobserved.", 17)
    return "\n".join([*body, "</g></svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    cli.add_argument("metric", choices=METRICS)
    cli.add_argument("panel", choices=SPLITS)
    args = cli.parse_args()
    with args.table.open(encoding="utf-8", newline="") as stream:
        sys.stdout.write(chart(records(stream), args.metric, args.panel))
