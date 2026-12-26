"""Render a complete preassigned pair of BA rotations at the first long milestone."""

import argparse
from pathlib import Path
from xml.etree import ElementTree

from .audit_structured_replication import require
from .reader_ba_diagnostic import anchors
from .reader_ba_long import audit_block, load


def render(parent, runs):
    audit_block(parent, runs, 2304)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="694" viewBox="0 0 1120 694"',
           ' role="img" aria-labelledby="title desc">',
           '<title id="title">Two operations through 12,288 updates</title>',
           '<desc id="desc">Each row compares one matched pair. Correct original answers with stop as a '
           'percentage of familiar practice, familiar validation and withheld BA validation.</desc>',
           '<rect width="1120" height="694" fill="#fcfcf9"/>',
           '<g font-family="system-ui, sans-serif" fill="#1a3444">']

    def label(x, y, body, size=14, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{body}</text>')

    def line(x, y, u, v, color, dash="none", width=1):
        out.append(f'<path d="M{x} {y} L{u} {v}" fill="none" stroke="{color}" '
                   f'stroke-dasharray="{dash}" stroke-width="{width}"/>')

    colors = ("#006596", "#ba481d")
    label(28, 37, "Two operations through 12,288 updates", 25, 700)
    label(28, 66, "Original answer and stop correct (%)    /    Each row shares initialization and order", 15)
    for j, name in enumerate(("Packet", "Sequence")):
        x = 831+121*j
        line(x, 34, x+30, 34, colors[j], ("none", "6 3")[j], 3)
        label(x+38, 39, name)
    cols = (("practice", "familiar", "Practice  /  familiar", 2304),
            ("validation", "familiar", "Validation  /  familiar", 1728),
            ("validation", "omitted", "Validation  /  BA", 576))
    pairs = list(zip(parent[:len(runs)], runs, strict=True))[-6:]
    for i in range(3):
        top = 133+i*164
        left, right = pairs[i], pairs[i+3]
        first = left[1]["design"]
        signal = first["cell"].split("_")[1]
        require(first["cell"] == "packet_"+signal and right[1]["design"]["cell"] == "sequence_"+signal
                and first["seed"] == right[1]["design"]["seed"], "Misaligned panel")
        label(28, top+46, first["seed"], 17, 700)
        label(28, top+69, signal.title(), 16)
        for c, (split, name, title, n) in enumerate(cols):
            x, width, height = 164+c*318, 277, 117
            if i == 0:
                label(x, top-27, f"{title}   (n = {n:,})", 15, 600)
            for tick in (0, 8, 16):
                y = top+height*(1-tick/16)
                line(x, y, x+width, y, "#ced8da")
                if not c:
                    label(x-11, y+4, str(tick), 12, anchor="end")
            y = top+height*(1-100/12/16)
            line(x, y, x+width, y, "#667579", "2 3")
            for step in (0, 2304, 6144, 12288):
                at = x+width*step/12288
                if step == 2304:
                    line(at, top, at, top+height, "#87929c", "4 3")
                if i == 2:
                    label(round(at, 1), top+height+21, f"{step:,}", 12, anchor="middle")
            for j, (a, b) in enumerate((left, right)):
                points = []
                for row in a["rows"]+b["rows"]:
                    cell = row["scores"][split]["cells"][name]["stages"][-1]
                    rate = 100*cell["exact"]/n
                    require(cell["common"]["families"] == n and 0 <= rate <= 16, "Review chart bounds")
                    points.append((x+width*row["step"]/12288, top+height*(1-rate/16)))
                xy = " ".join(f"{u:.2f},{v:.2f}" for u, v in points)
                dash = ("none", "6 3")[j]
                out.append(f'<polyline points="{xy}" fill="none" stroke="{colors[j]}" '
                           f'stroke-width="2.4" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
                for u, v in points:
                    out.append(f'<circle cx="{u:.2f}" cy="{v:.2f}" r="{2.4-j*.8}" fill="{colors[j]}"/>')
    label(623, 632, "Cumulative updates", 15, 600, "middle")
    label(28, 669, "Vertical mark at the original 2,304 updates. Dotted reference is 1/12 for a constant valid response.", 15)
    out.append("</g></svg>")
    svg = "\n".join(out)+"\n"
    ElementTree.fromstring(svg)
    return svg


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    parent, _ = anchors()
    text = render(parent, load(args.source))
    if args.check:
        require(args.output.read_text() == text, "Chart drift")
    else:
        with args.output.open("x") as f:
            f.write(text)


if __name__ == "__main__":
    main()
