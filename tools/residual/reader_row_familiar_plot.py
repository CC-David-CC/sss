"""Display six-view retention and bounds after setting aside only BA requests."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_substeps_row_report import ARMS, REPORTS, SEEDS, SIZES, STEP, require


def select(rows, end):
    keep = {}
    expected = set(product([v for v in REPORTS if v <= end], SEEDS, ARMS, SIZES))
    for row in rows:
        step, seed = (int(row[k]) for k in ("later", "seed"))
        key = (step, seed, row["arm"], row["panel"])
        require(key in expected and int(row["earlier"]) == step-STEP, "Unexpected comparison")
        expected.remove(key)
        n = SIZES[key[-1]]*3//2
        a, b, c = (int(row[k]) for k in ("strict_kept", "familiar_both_min", "familiar_both_max"))
        require(int(row["before_total"]) == int(row["after_total"]) == n and 0 <= a <= b <= c <= n,
                "Inconsistent range")
        if step == end and key[-1] != "practice":
            keep[key[1:]] = (a, b, c)
    require(end in REPORTS and not expected and len(keep) == 18, "Incomplete comparison")
    return keep


def graphic(rows, end):
    values = select(rows, end)
    title = "Which questions stayed solved?"
    desc = (f"Paired counts at {end-STEP:,} and {end:,} updates. Compare six-view successes "
            "with bounds for groups passing every familiar instruction at both readings.")
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 860" role="img" '
           'aria-labelledby="title desc" font-family="DejaVu Sans, sans-serif" fill="#193737">',
           f'<title id="title">{title}</title><desc id="desc">{desc}</desc>']

    def rect(x, y, width, height, color):
        out.append(f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="{height}" fill="{color}"/>')

    def label(x, y, text, size=16, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{escape(text)}</text>')

    strict, extra, unknown, empty = "#123d54", "#178472", "#e1ae51", "#e8eeeb"
    rect(0, 0, 1160, 860, "#ffffff")
    label(32, 44, title, 32, 700)
    label(32, 78, f"1,728 starts per panel · {end-STEP:,} and {end:,} updates · starting programs AA, AB and BB", 20)
    for x, color, text in [(32, strict, "All six views"), (240, extra, "Additional guaranteed after excluding BA"),
                           (692, unknown, "Possible extra"), (924, empty, "Still fail")]:
        rect(x, 103, 22, 16, color)
        label(x+30, 118, text, 17)
    label(32, 164, "Seed", 16, 700)
    label(100, 164, "Layout", 16, 700)
    for y in (358, 550):
        rect(32, y, 1096, 1, "#c8d4d1")
    for j, panel in enumerate(("fresh", "validation")):
        x = 211+467*j
        label(x, 164, panel.capitalize(), 19, 700)
        label(x+438, 164, "All six   /   Without BA", 15, 700, "end")
        for i, (seed, arm) in enumerate(product(SEEDS, ARMS)):
            y = 195+61*i+9*(i//3)
            if j == 0:
                if not i % 3:
                    label(32, y+25, str(seed), 18, 700)
                label(100, y+25, arm.capitalize(), 17)
            a, b, c = values[seed, arm, panel]
            out.append(f'<g><title>{panel}, {seed}, {arm}. All six {a}. Without BA {b} to {c}.</title>')
            label(x+438, y, f"{a:,}   /   {b:,}–{c:,}", 16, 600, "end")
            for l, r, color in [(0, a, strict), (a, b, extra), (b, c, unknown), (c, 1728, empty)]:
                rect(x+l*438/1728, y+8, (r-l)*438/1728, 16, color)
            out.append("</g>")
    label(32, 797, "Two thirds of familiar groups contain a BA edit. Each range sets aside BA requests only.", 18)
    label(32, 830, "The original six-view score stands. Gold shows uncertainty from missing intersections in the saved counts.", 17)
    return ("\n".join(out)+"\n</svg>\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("end", type=int, choices=REPORTS)
    args = parser.parse_args()
    with args.csv.open(newline="", encoding="utf-8") as source:
        sys.stdout.buffer.write(graphic(csv.DictReader(source), args.end))
