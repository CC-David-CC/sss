"""Render the first paired memory curves from public aggregate counts."""

import csv
import sys
from math import log2
from pathlib import Path
from xml.sax.saxutils import escape

MODES = {"compact": "Compact", "sql": "SQL", "packet": "JSON packet"}
COLORS = {"packet": "#006c69", "sequence": "#5041aa"}
INK = "#142f46"
SLATE = "#445e74"
STEPS = (0, 32, 96, 192, 384, 768, 1024, 1250, 1536, 2048, 3072, 4096, 6144, 8192, 9216, 12288, 12500)


def figure(rows):
    book = {}
    for r in rows:
        key = r["reader"], r["format"], int(r["step"])
        if key in book or not 0 <= int(r["fresh"]) <= 128:
            raise ValueError("Repeated or invalid point")
        book[key] = r
    if set(book) != {(a, m, i) for a in COLORS for m in MODES for i in STEPS}:
        raise ValueError("Missing or unexpected run")
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 580" width="1080" height="580" role="img">',
           '<title>Six readers across the first 100,000 memory lessons</title>',
           '<desc>Exact verified paths on fresh histories, then results on unseen combinations.</desc>',
           '<rect width="1080" height="580" fill="#f9fbfc"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, text, size=16, color=INK, bold=False, align="start"):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{align}" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}">{escape(str(text))}</text>')

    def line(x, y, x2, y2, color="#d8e1e8", width=1, dash="none"):
        out.append(f'<path d="M{x},{y} L{x2},{y2}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    label(30, 40, "New histories with familiar questions", 27, bold=True)
    label(30, 70, "Exact paths out of 128 on verified prefixes", 17, SLATE)
    for j, (arch, color) in enumerate(COLORS.items()):
        x = 680 + j*175
        line(x, 48, x+36, 48, color, 4, "6 3" if j else "none")
        label(x+44, 54, arch.title(), 17, color, True)
    for j, (mode, name) in enumerate(MODES.items()):
        left = 72+j*349

        def xpos(i):
            return left+265*log2(1+i/64)/log2(1+12500/64)

        label(left, 112, name, 20, bold=True)
        for n in (0, 64, 128):
            y = 285-1.22*n
            line(left, y, left+265, y)
            label(left-9, y+5, n, 14, SLATE, align="end")
        for i, title in ((0, "0"), (256, "256"), (1250, "1,250"), (12500, "12,500")):
            label(round(xpos(i)), 308, title, 14, SLATE, align="middle")
        for arch, color in COLORS.items():
            pts = [(xpos(i), 285-1.22*int(book[arch, mode, i]["fresh"])) for i in STEPS]
            coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            dash = "none" if arch == "packet" else "5 3"
            out.append(f'<polyline fill="none" stroke="{color}" points="{coords}" '
                       f'stroke-dasharray="{dash}" stroke-width="3"/>')
    label(540, 338, "Training updates · log₂(1 + updates / 64) spacing", 15, SLATE, align="middle")
    line(30, 357, 1050, 357)
    label(30, 394, "New combinations after 12,500 updates", 24, bold=True)
    label(30, 420, "Correct out of 32", 16, SLATE)
    for i, name in enumerate(("First call", "All calls", "Answer given results")):
        label(30, 478+i*36, name, 17, bold=i==1)
    for j, (mode, name) in enumerate(MODES.items()):
        for k, (arch, color) in enumerate(COLORS.items()):
            x = 305+j*263+k*131
            if not k:
                label(x+65, 421, name, 17, bold=True, align="middle")
            label(x, 448, arch.title(), 15, color, True, "middle")
            for i, col in enumerate(("ops_first", "ops_all_calls", "ops_given_results")):
                n = int(book[arch, mode, 12500][col])
                if not 0 <= n <= 32:
                    raise ValueError("Invalid request count")
                label(x, 478+i*36, n, 19, "#9b3512" if i==1 else INK, True, "middle")
    return "\n".join([*out, "</g></svg>"])


if __name__ == "__main__":
    with Path(sys.argv[1]).open(newline="") as source:
        print(figure(csv.DictReader(source)))
