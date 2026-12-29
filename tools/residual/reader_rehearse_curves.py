"""Compare all nine rehearsal histories on the same ten equally spaced readings."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from sss.suites.ascii_school.reader_key_rank import require
from .reader_rehearse_fit import FAMILIAR, FIT, GRID, HIGH, MILESTONES, STRICT
from .reader_rehearse_timeline import ARMS, CUT, END, N, SEEDS, SPLITS, START, TIMES

INK = "#193145"
COLORS = ("#184d74", "#b34a18", "#007665")
ARMLABEL = dict(sham="Discard", target="Target", swap="Swap")
STYLES = ("familiar", "transfer", "calls")
TITLES = dict(familiar="How well did the reader learn the familiar programs?",
              transfer="Can the reader combine B and A without a rewrite?",
              calls="Where does the handoff between two calls fail?")


def count(record, name, n):
    """Reject fractional, ambiguous or missing counts in the table."""
    val = str(record[name])
    require(val and val.isascii() and val.isdecimal() and str(int(val)) == val and 0 <= int(val) <= n,
            "Unexpected count in "+name)
    return int(val)


def curves(rows, style, panel):
    """Check the whole measurement schedule before selecting a single panel."""
    practice = style == "familiar"
    require(style in STYLES and ((practice and panel is None) or (not practice and panel in SPLITS)),
            "Wrong chart or panel")
    n = 3*N if practice else N
    out = {}
    for r in rows:
        s, a = count(r, "seed", max(SEEDS)), r["arm"]
        t = count(r, "offset", END)
        k = s, a, t, None if practice else r["panel"]
        require(k not in out and count(r, "n", n) == n
                and count(r, "step", START+END) == START+t, "Different reading")
        if practice:
            vals = tuple(count(r, field, n) for field in ("practice", "fresh", "validation"))
            require(vals[0] == sum(count(r, op, N) for op in FAMILIAR)
                    and count(r, "regular", 1) == int(t in GRID), "Unmatched practice")
        else:
            b, v, z, strict, native, complete = (count(r, field, N) for field in (
                "b_returned", "true_a", "path", "strict", "BA", "BA_strict"))
            require(max(0, b+v-N) <= z <= min(b, v) and strict <= z and complete <= native,
                    "Impossible path or strict count")
            require([v-z, b-z, N-b-v+z] == [count(r, k, n) for k in
                                           ("b_only_failed", "a_only_failed", "both_failed")],
                    "Unmatched handoff")
            vals = (native, complete, strict) if style == "transfer" else (b, v, z)
        out[k] = vals
    require(out.keys() == set(product(SEEDS, ARMS, TIMES, (None,) if practice else SPLITS)),
            "Incomplete histories")
    return {(s, a): [out[s, a, t, panel] for t in GRID] for s, a in product(SEEDS, ARMS)}


def chart(rows, style, panel=None):
    cells = curves(rows, style, panel)
    practice = style == "familiar"
    total = 3*N if practice else N
    title = TITLES[style]
    sub = "AA, AB, BB   /   Originals only" if practice else f"B then A   /   {panel.title()} panel"
    labels = dict(familiar=("Practice", "Fresh", "Validation"),
                  transfer=("One prompt, original", "One prompt, all six views", "Two calls, all six views"),
                  calls=("B returns the key", "A with the correct key", "Both calls work"))[style]
    goal = (f"Familiar fit requires {FIT} on practice and {HIGH} on fresh tables at +12,288 and +24,576."
            if practice else
            f"Transfer requires at least {STRICT} of the same {total} starts to pass all six views at +12,288 and +24,576."
            if style == "transfer" else
            "B must produce the right key and stop. A must use it, give the final answer and stop.")
    body = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1320 1090" width="1320" height="1090" '
            'role="img" aria-labelledby="title desc">',
            f'<title id="title">{title} {sub}</title>',
            f'<desc id="desc">{goal} Each card shows a single training trajectory. The last interval has '
            'no extra practice.</desc>',
            '<rect width="1320" height="1090" fill="#f7f8f6"/>',
            '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=16, bold=False, color=INK, anchor="start"):
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                    f'fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def box(x, y, w, h, fill, radius=0):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>')

    def symbol(i, x, y):
        color = COLORS[i]
        if i == 0:
            body.append(f'<circle cx="{x}" cy="{y}" r="6" stroke="{color}" stroke-width="2" fill="white"/>')
        elif i == 1:
            body.append(f'<path d="M{x} {y-5}l5 5-5 5-5-5Z" fill="{color}"/>')
        else:
            box(x-2.7, y-2.7, 5.4, 5.4, color)

    text(31, 43, title, 28, True)
    text(1288, 42, sub, 16, True, "#426071", "end")
    text(31, 78, goal, 18)
    for j, label in enumerate(labels):
        x = 43+298*j
        symbol(j, x, 113)
        text(x+17, 119, label, 16, True, COLORS[j])
    box(931, 103, 20, 20, "#ede2f6")
    text(964, 119, "After the last reminder", 16, True)
    text(31, 158, f"Correct out of {total}", 16, True)
    text(1288, 158, "Updates after 49,152 steps of single-operation training", 16, False, "#426071", "end")
    require(GRID[-2:] == (CUT, END), "Changed withdrawal clock")
    for i, (arm, seed) in enumerate(product(ARMS, SEEDS)):
        left, top = 28+(i % 3)*426, 177+(i // 3)*249
        vals = cells[seed, arm]
        box(left, top, 412, 237, "#ffffff", 9)
        text(left+16, top+26, ARMLABEL[arm], 18, True)
        text(left+395, top+26, f"Reader {seed}", 16, False, "#466179", "end")
        x0, y0, span, height = left+54, top+168, 333, 116
        xs = [x0+37*j for j in range(len(GRID))]
        box(xs[GRID.index(CUT)], y0-height-7, 44, height+14, "#f3edf9")
        for level in (0, total//2, total):
            y = y0-height*level//total
            box(x0, y, span, 1, "#c4d1d6")
            text(x0-10, y+5, level, 15, color="#47657a", anchor="end")
        for j in (0, 2, 4, 6, 8):
            focus = GRID[j] in MILESTONES
            text(xs[j], y0+23, f"{GRID[j]:,}", 15, focus, INK if focus else "#47657a", "middle")
        text(left+16, top+221, f"At +{END:,}", 15, True)
        for j, color in enumerate(COLORS):
            points = [(x, round(y0-height*v[j]/total, 2)) for x, v in zip(xs, vals, strict=True)]
            pair = " ".join(f"{x},{y}" for x, y in points)
            dash = ("none", "7 4", "3 3")[j]
            body.append(f'<polyline points="{pair}" fill="none" stroke="{color}" '
                        f'stroke-width="2.4" stroke-dasharray="{dash}"/>')
            for (x, y), row, t in zip(points, vals, GRID, strict=True):
                body.append(f'<g><title>{seed} {ARMLABEL[arm]}, +{t:,}. {labels[j]} {row[j]}/{total}</title>')
                symbol(j, x, y)
                body.append("</g>")
            n = left+156+83*j
            symbol(j, n, top+215)
            text(n+14, top+221, vals[-1][j], 17, True, color)
    box(30, 938, 1258, 2, "#c7d5d9")
    text(31, 974, "Checks are 3,072 updates apart. The last reminder is at +24,576. The final check is at +27,648.", 17)
    text(31, 1010, "Target rehearses B keys and A values. Swap reverses the roles. Discard ignores the extra gradient.", 17)
    text(31, 1046, "The final values appear under each plot. A line connects readings and can hide losses between checks.", 17)
    return "\n".join([*body, "</g></svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    cli.add_argument("style", choices=STYLES)
    cli.add_argument("--panel", choices=SPLITS)
    args = cli.parse_args()
    with args.table.open(encoding="utf-8", newline="") as stream:
        sys.stdout.write(chart(csv.DictReader(stream), args.style, args.panel))
