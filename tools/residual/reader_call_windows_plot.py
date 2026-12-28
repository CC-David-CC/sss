"""Display the same two value calls across schedules, readers and checkpoints."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from sss.suites.ascii_school.reader_substeps import ENDPOINTS, SCHEDULES, SEEDS
from .reader_substeps import require
from .reader_substeps_paired import ARCHES

SIZES = {"practice": 768, "validation": 576, "fresh": 576}
STYLES = (("interleaved", "Interleaved", "#007567", ""),
          ("staged", "In stages", "#c65419", "10 4"),
          ("direct", "Composition only", "#465b78", "3 3"))


def series(rows, panel):
    """Check every input row, including the controls outside the plotted panel."""
    require(panel in ("fresh", "validation"), "Expected development panel")
    need = set(product(ARCHES, SEEDS, SCHEDULES, SIZES, ("26", "30"), ENDPOINTS[1:]))
    points, kept = {}, {}
    for row in rows:
        earlier, later, seed, n = [int(row[k]) for k in ("earlier", "later", "seed", "n")]
        arch, arm, split, prompt = [row[k] for k in ("arch", "schedule", "panel", "prompt")]
        key = arch, seed, arm, split, prompt
        require((*key, later) in need and earlier+12288 == later and n == SIZES[split],
                "Unexpected comparison")
        need.remove((*key, later))
        old, new = (int(row[k+"_strict"]) for k in ("before", "after"))
        count = int(row["path_kept"])
        require(max(0, old+new-n) <= count <= min(old, new), "Invalid path retention")
        for prefix, clock, strict in (("before", earlier, old), ("after", later, new)):
            a, b, both, neither = [int(row[prefix+"_"+k]) for k in ("a", "b", "both", "neither")]
            require(0 <= strict <= both <= min(a, b) <= max(a, b) <= n
                    and neither == n-a-b+both >= 0, "Invalid path count")
            stamp = (*key, clock)
            v = a, b, both, neither, strict
            require(points.setdefault(stamp, v) == v, "Disagreeing endpoints")
        if split == panel and prompt == "26" and later == ENDPOINTS[-1]:
            kept[arch, seed, arm] = count
    require(not need, "Incomplete comparison")
    paths = {k: [points[(*k, panel, "26", step)][2] for step in ENDPOINTS] for k in kept}
    return paths, kept


def plot(rows, panel):
    values, kept = series(rows, panel)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="810" '
           'viewBox="0 0 1120 810" role="img" aria-labelledby="title description">',
           '<title id="title">When did both lookup calls work?</title>',
           '<desc id="description">Each chart follows one reader on 576 '+panel+
           ' questions. The accompanying CSV gives exact counts for every schedule and panel.</desc>',
           '<rect width="1120" height="810" fill="white"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#19324d">']

    def text(x, y, label, size=14, bold=False, anchor="start", color="#19324d"):
        weight = 700 if bold else 400
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(str(label))}</text>')

    def path(pts, color, style, width=3):
        dash = f' stroke-dasharray="{style}"' if style else ""
        coords = " ".join(f"{x},{y:.2f}" for x, y in pts)
        out.append(f'<polyline fill="none" points="{coords}" stroke="{color}" '
                   f'stroke-width="{width}"{dash}/>')

    text(31, 41, "When did both lookup calls work?", 30, True)
    text(31, 74, f"{panel.capitalize()} tables · An external caller translates B’s value into A’s key. "
                 "Both answers must be correct and stop.", 17)
    for x, (_, name, color, style) in zip((32, 230, 395), STYLES, strict=True):
        path([(x, 104), (x+35, 104)], color, style)
        text(x+46, 109, name, 15, True, color=color)
    text(1088, 109, "Correct paths out of 576", 15, anchor="end")
    for i, arch in enumerate(ARCHES):
        for j, seed in enumerate(SEEDS):
            left, top = 31+360*j, 134+286*i
            out.append(f'<rect x="{left}" y="{top}" width="338" height="266" rx="8" '
                       'stroke="#d1dfe3" fill="#fcfdfd"/>')
            text(left+15, top+27, f"{arch.capitalize()} reader {seed}", 17, True)
            x = [left+55+87*k for k in range(4)]

            def y(number):
                return top+178-number*128/576

            for tick in (0, 288, 576):
                text(left+42, y(tick)+4, tick, 13, anchor="end")
                path([(x[0], y(tick)), (x[-1], y(tick))], "#cbd8dc", "", 1)
            for xx, step in zip(x, ENDPOINTS, strict=True):
                text(xx, top+201, f"{step:,}", 12, anchor="middle")
            for arm, _, color, style in reversed(STYLES):
                numbers = values[arch, seed, arm]
                points = list(zip(x, map(y, numbers), strict=True))
                path(points, color, style)
                for (xx, yy), n in zip(points, numbers, strict=True):
                    out.append(f'<circle cx="{xx}" cy="{yy:.2f}" r="4" fill="{color}" '
                               f'stroke="white"><title>{arm}, {n} correct</title></circle>')
            row = arch, seed, "interleaved"
            text(left+15, top+227, "Interleaved", 14, True, color=STYLES[0][2])
            text(left+322, top+227, " → ".join(map(str, values[row])), 14, True, "end")
            text(left+15, top+250, "Complete groups kept", 14)
            text(left+322, top+250, f"{kept[row]} / 576", 14, True, "end")
    text(31, 731, "The horizontal axis counts training updates. Lines join measured checkpoints only.", 16)
    text(31, 760, "Complete groups kept require both calls on all six versions at 36,864 and 49,152 updates with interleaving.", 16)
    text(31, 789, "No reader practiced B followed by A. The external caller chose which instruction to send next.", 16)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("panel", choices=("fresh", "validation"))
    args = parser.parse_args()
    with args.source.open(encoding="utf-8", newline="") as src:
        sys.stdout.write(plot(csv.DictReader(src), args.panel))
