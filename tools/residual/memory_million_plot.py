"""Render four memory diagnostics using only the published aggregate counts."""

import argparse
from math import log2
from pathlib import Path
from xml.sax.saxutils import escape

from .memory_million import GRID, validate
from .memory_plot import COLORS, INK, MODES, SLATE


def render(book):
    mode = MODES[book["packet", 0]["format"]]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 678" width="1060" height="678" role="img">',
        f'<title>One million {mode} lessons with two readers</title>',
        '<desc>Matched development counts over time on correct prefixes. Dots mark the assessments. '
        'All calls and answers given results are scored separately on the same 32 requests.</desc>',
        '<rect width="1060" height="678" fill="#f8fbfd"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def text(x, y, body, size=15, fill=INK, align="start", bold=False):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{fill}" '
                     f'font-size="{size}" font-weight="{700 if bold else 400}">{escape(str(body))}</text>')

    def dash(arch):
        return "5 4" if arch == "sequence" else "none"

    text(32, 40, f"{mode} memory calls through 125,000 updates", 24, bold=True)
    text(32, 70, "Correct counts on reference prefixes  ·  26 readings per reader", 16, SLATE)
    for j, (arch, color) in enumerate(COLORS.items()):
        x = (760 if mode == "JSON packet" else 705) + 144*j
        lines.append(f'<path d="M{x},41 h32" stroke="{color}" stroke-width="4" stroke-dasharray="{dash(arch)}"/>')
        text(x+39, 46, "Sequential" if j else "Packet", 15, color, bold=True)
    panels = (("fresh", "Familiar tasks on new histories", 128),
              ("hidden", "Same tasks with observations hidden", 128),
              ("ops_all_calls", "New combinations · every call correct", 32),
              ("ops_given_results", "New combinations · answer given results", 32))
    for j, (field, title, total) in enumerate(panels):
        left, bottom = 72 + 503*(j % 2), 285 + 256*(j//2)

        def x(step):
            return round(left + 400*log2(1+step/64)/log2(1+GRID[-1]/64), 1)

        def y(value):
            return round(bottom - 144*value/total, 1)

        text(left-17, bottom-167, title, 17, bold=True)
        for v in range(0, total+1, total//4):
            lines.append(f'<path d="M{left},{y(v)} h400" stroke="#d9e1e6"/>')
            text(left-10, y(v)+4, v, 13, SLATE, align="end")
        for tick in (0, 384, 1250, 12500, 125000):
            text(x(tick), bottom+23, f"{tick:,}", 13, SLATE, "middle")
        for i, (arch, color) in enumerate(COLORS.items()):
            values = [int(book[arch, step][field]) for step in GRID]
            pts = " ".join(f"{x(s)},{y(v)}" for s, v in zip(GRID, values))
            lines.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="{2 if i else 4}" '
                         f'fill="none" stroke-linejoin="round" stroke-dasharray="{dash(arch)}"/>')
            for step, v in zip(GRID, values):
                lines.append(f'<circle cx="{x(step)}" cy="{y(v)}" r="{2 if i else 3.3}" fill="{color}">'
                             f'<title>{arch.title()} at {step:,} updates · {v}/{total}</title></circle>')
            name = "Sequential" if i else "Packet"
            text(left+186*i, bottom+49, f"{name}  {values[-1]}/{total}", 15, color, bold=True)
    text(32, 639, "Updates on a log scale shifted by 64. The two labels below each plot give the last reading.", 15, SLATE)
    text(32, 662, "The call score excludes the answer. The answer score uses verified calls and observations. See the table for free generation.", 14, SLATE)
    return "\n".join([*lines, "</g></svg>"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    prefix = Path(__file__).resolve().parents[2]/"docs/residual/episodic-memory/through100k.csv"
    print(render(validate(args.csv.read_text(), prefix.read_text())), end="")
