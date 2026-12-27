"""Trace the same single-read question across the interleaved histories."""

import argparse

from sss.suites.ascii_school.reader_substeps import ENDPOINTS, READINGS
from .reader_substeps_control_pairs import align
from .reader_substeps_trajectories import SEEDS, cohort, require

ARCHES = ("packet", "sequence")
LINES = (("Row located", "#3f5788"), ("Stopped answer", "#d36126"), ("All edits", "#00755e"))


def series(blocks, end):
    points = []
    for block in blocks:
        for row in block["rows"]:
            cell = row["scores"]["fresh"]["fields"]["26"]
            score = cell["stages"][-1]
            point = row["step"], cell["block4"]["right"], score["exact"], score["strict"]
            require(cell["membership"]["n"] == 1152 and 0 <= point[1] <= 1152 and
                    0 <= point[3] <= point[2] <= 1152, "Incomplete value panel")
            points.append(point)
    require([p[0] for p in points] == [s for s in READINGS if s <= end], "Incomplete curve")
    return points


def draw(runs, end):
    align(runs, "interleaved", end)
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="730" viewBox="0 0 1280 730" '
             'role="img" aria-labelledby="title desc">',
             '<title id="title">Does locating the row lead to the right answer?</title>',
             '<desc id="desc">Six interleaved readers on 1,152 single-read requests. '
             'Horizontal distance is proportional to total updates.</desc>',
             '<rect width="100%" height="100%" fill="#fffdf9"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="#182f40">']

    def label(x, y, value, size=14, anchor="start", weight=400):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                     f'font-weight="{weight}">{value}</text>')

    label(40, 43, "Does locating the row lead to the right answer?", 28, weight=700)
    label(40, 76, "Interleaved practice   /   1,152 fresh single reads per reader   /   Prompt 26", 17)
    for j, (name, color) in enumerate(LINES):
        x = 40+232*j
        lines.append(f'<path d="M{x} 109h30" stroke="{color}" stroke-width="4"/>')
        label(x+42, 114, name, 16, weight=700)
    for i, arch in enumerate(ARCHES):
        for j, seed in enumerate(SEEDS):
            x, y = 86+405*j, 370+264*i
            label(x, y-208, f"{arch.title()}   /   {seed}", 17, weight=700)
            for t in range(5):
                h = y-47*t
                lines.append(f'<path d="M{x} {h}h323" stroke="#c8d3da"/>')
                label(x-11, h+5, f"{25*t}%", anchor="end")
                label(x+323*t/4, y+23, f"{end*t//4:,}", 13, "middle")
            data = series(runs[arch][seed], end)
            for k, (name, color) in enumerate(LINES, 1):
                coords = [(x+323*p[0]/end, y-188*p[k]/1152) for p in data]
                curve = " ".join(f"{a:.2f},{b:.2f}" for a, b in coords)
                lines.append(f'<polyline points="{curve}" fill="none" stroke="{color}" '
                             'stroke-width="3" stroke-linejoin="round"/>')
                for p, (a, b) in zip(data, coords, strict=True):
                    lines.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="3.3" fill="{color}">'
                                 f'<title>{arch} {seed}, {p[0]:,} updates, {name}, {p[k]:,}/1,152</title></circle>')
    label(40, 704, "Total updates across all three tasks. Dots mark assessments. Overlapping lines can hide equal scores.", 16)
    return "\n".join(lines+["</g>", "</svg>", ""])


def chart(end):
    return draw({arch: cohort(arch, "interleaved", end) for arch in ARCHES}, end)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=ENDPOINTS)
    print(chart(parser.parse_args().end), end="")
