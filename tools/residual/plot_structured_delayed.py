"""Render the four observed trajectories from the audited pilot. Standard library only."""

from math import ceil
from xml.sax.saxutils import escape

from .audit_structured_delayed import BRANCHES, ROOT, audit

NAMES = ("Keep teaching", "Full fine-tune", "Drop hints only", "Reset only")
COLORS = ("#115c91", "#af4004", "#137557", "#785497")


def render(runs):
    if tuple(run["branch"] for run in runs) != BRANCHES:
        raise ValueError("Unexpected order")
    data = [[r for r in d["rows"] if r["step"] >= 768] for d in runs]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 816" width="1120" height="816" role="img" aria-labelledby="title desc">',
        '<title id="title">When does the 30M packet model learn?</title>',
        '<desc id="desc">Four runs start at identical weights at update 768. '
        'Lines connect readings. Panel scales differ. See the table for exact scores.</desc>',
        '<rect width="1120" height="816" fill="#f6f8fc"/>',
        '<g font-family="DejaVu Sans, Arial, sans-serif" fill="#172b46">',
    ]

    def text(x, y, label, size=14, color="#172b46", weight=400, anchor="start"):
        parts.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}" '
                     f'font-size="{size}" font-weight="{weight}">{escape(str(label))}</text>')

    def line(x1, y1, x2, y2, color, width=1, dash="none"):
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def mark(index, x, y, radius=3.2):
        color = COLORS[index]
        if index in (0, 2):
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="{color}"/>')
        else:
            parts.append(f'<rect x="{x-radius:.1f}" y="{y-radius:.1f}" width="{2*radius}" '
                         f'height="{2*radius}" fill="{color}"/>')

    text(34, 44, "Practice, lookup and transfer", 30, weight=700)
    text(35, 75, "30.45M packet model   /   seed 7310   /   same starting weights at update 768", 16, "#425675")
    for i, title in enumerate(NAMES):
        x = 37+i*266
        line(x, 112, x+39, 112, COLORS[i], 3, "6 4" if i >= 2 else "none")
        mark(i, x+20, 112, 4)
        text(x+50, 118, title, 16, COLORS[i], 700)
    specs = (
        ("fit", "Practice answers", "Correct across 768 repeated examples", 768),
        ("exact", "Validation answers", "Correct across 48 original queries", 48),
        ("trace_groups", "Helper finds the right row", "All eight versions correct in each of 48 groups", 48),
        ("groups", "Model answers the whole group", "All eight answers correct through stop", 48),
    )
    for panel, (key, name, subtitle, count) in enumerate(specs):
        left, top = 28+542*(panel % 2), 144+302*(panel//2)
        parts.append(f'<rect x="{left}" y="{top}" width="522" height="285" rx="12" fill="#ffffff" stroke="#dbe1ed"/>')
        text(left+20, top+35, name, 20, weight=700)
        text(left+20, top+60, subtitle, 14, "#475f7e")
        maxval = max(row[key] for arm in data for row in arm)
        limit = count if key != "exact" else min(count, max(12, 4*ceil(maxval/4)))
        def x(step):
            return left+64+421*(step-768)/11520
        def y(number):
            return top+236-141*number/limit

        for j in range(5):
            val = j*limit//4
            line(x(768), y(val), x(12288), y(val), "#dfe5ef")
            text(left+51, y(val)+4, val, 13, "#506580", anchor="end")
        for t in (768, 3072, 6144, 9216, 12288):
            text(x(t), top+263, f"{t:,}", 12, "#506580", anchor="middle")
        if maxval == 0:
            text(left+272, top+162, f"All four runs scored 0/{count}", 18,
                 "#273f59", 700, "middle")
            text(left+272, top+188, "at every scheduled reading", 14,
                 "#4d6080", 400, "middle")
            line(x(768), y(0), x(12288), y(0), "#223e64", 3)
            for point in data[0]:
                parts.append(f'<circle cx="{x(point["step"]):.1f}" cy="{y(0):.1f}" r="3.5" fill="#223e64"/>')
            continue
        for i, arm in enumerate(data):
            for a, b in zip(arm, arm[1:]):
                line(x(a["step"]), y(a[key]), x(b["step"]), y(b[key]), COLORS[i],
                     2.8 if i < 2 else 2.0, "6 4" if i >= 2 else "none")
            for p in arm:
                mark(i, x(p["step"]), y(p[key]))
    text(34, 771, "Horizontal axis shows total updates. Each point is a measurement. Vertical scales differ.", 15, "#324b6c")
    text(34, 797, "The helper selects a row independently. Only generated answers count toward task accuracy.", 15, "#324b6c")
    parts.extend(("</g>", "</svg>"))
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    with (ROOT/"learning.svg").open("x") as f:
        f.write(render(audit()))
