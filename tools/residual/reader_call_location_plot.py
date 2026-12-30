"""Compare finding the row and answering on the same standalone value probes."""

import argparse
import csv
from itertools import product
from pathlib import Path
import sys

from .reader_call_persistence_plot import ARCHES, SEEDS, SPLITS
from .reader_substeps import require

STEPS = tuple(range(49152, 73729, 3072))
BLUE = "#115d87"
RUST = "#a44819"


def points(rows, panel):
    """Require one observation per seed, architecture and plotted update."""
    require(panel in SPLITS, "Unknown development panel")
    pending = set(product(SEEDS, ARCHES, STEPS))
    values = {}
    for r in rows:
        step = int(r["step"])
        if r["panel"] != panel or step < STEPS[0]:
            continue
        key = int(r["seed"]), r["arch"], step
        require(key in pending, "Unexpected or repeated reading")
        pending.remove(key)
        row, answer, strict, stop, n = (int(r[k]) for k in ("row", "exact", "strict", "stop", "n"))
        # The answer can be correct even when the top-ranked row is wrong.
        require(n == 1152 and 0 <= row <= n and 0 <= strict <= answer <= stop <= n,
                "Invalid standalone counts")
        values[key] = row, answer, strict
    require(not pending, "Missing reading")
    return values


def plot(rows, panel):
    data = points(rows, panel)
    title = "Finding the row and returning its value"
    subtitle = f"{panel.capitalize()} tables · Single lookup · 1,152 original requests per reading"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1170" height="1036" viewBox="0 0 1170 1036"'
           ' role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title>',
           f'<desc id="desc">{subtitle}. Six readers at nine checkpoints. Row and answer are separate '
           'counts on the same requests. Groups additionally require four edits.</desc>',
           '<rect width="1170" height="1036" fill="#fff"/><g font-family="DejaVu Sans,sans-serif">']

    def text(x, y, s, size=15, color="#173744", bold=False, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" '
                   f'font-weight="{700 if bold else 400}" font-size="{size}">{s}</text>')

    def marker(x, y, series):
        if series == 0:
            svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="{BLUE}" stroke-width="2.5"/>')
        else:
            svg.append(f'<rect x="{x-3.5}" y="{y-3.5}" width="7" height="7" fill="{RUST}"/>')

    text(30, 42, title, 30, bold=True)
    text(30, 73, subtitle, 18)
    for j, (x, label, color) in enumerate(((38, "Right row ranked first", BLUE),
                                           (330, "Correct answer and stop", RUST))):
        marker(x, 106, j)
        text(x+16, 112, label, 17, color, True)
    text(664, 112, "A square inside a circle means similar counts.", 16)
    for i, seed in enumerate(SEEDS):
        y = 163+278*i
        for col, arch in enumerate(ARCHES):
            x = 30+572*col
            text(x, y, f"{arch.capitalize()}   {seed}", 21, bold=True)
            values = [data[seed, arch, step] for step in STEPS]
            bottom = y+145
            for n in (0, 576, 1152):
                yp = bottom-n/9
                text(x+42, yp+5, f"{n:,}", 14, anchor="end")
                svg.append(f'<path d="M{x+52},{yp} h466" stroke="#c9d2d6"/>')
            for j in (0, 4, 8):
                text(x+59+56*j, bottom+24, f"{STEPS[j]:,}", 14, anchor="middle")
            for series, color in enumerate((BLUE, RUST)):
                xy = [(x+59+56*j, round(bottom-v[series]/9, 2)) for j, v in enumerate(values)]
                path = " ".join(f"{a},{b}" for a, b in xy)
                dash = ' stroke-dasharray="7 4"' if series else ""
                svg.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>')
                for a, b in xy:
                    marker(a, b, series)
            peak = max(range(len(values)), key=lambda j: values[j][0])
            for line, (label, j) in enumerate((("Row peak", peak), ("Last check", -1))):
                row, answer, groups = values[j]
                base = bottom+55+line*24
                text(x, base, f"{label} · {STEPS[j]:,}", 15)
                text(x+263, base, f"{row:,} rows", 15, BLUE, True, "end")
                text(x+402, base, f"{answer:,} answers", 15, RUST, True, "end")
                text(x+536, base, f"{groups:,} groups", 15, anchor="end")
    svg.append('<path d="M30 966 H1142" stroke="#bacbcf" stroke-width="2"/>')
    text(30, 993, "Readings are 3,072 updates apart. Ties for the highest row count go to the earliest reading.", 16)
    text(30, 1019, "Groups require the original and four edits. These single lookups do not measure two-step success.", 16)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("panel", choices=SPLITS)
    args = cli.parse_args()
    with args.source.open(encoding="utf-8", newline="") as stream:
        sys.stdout.write(plot(csv.DictReader(stream), args.panel))
