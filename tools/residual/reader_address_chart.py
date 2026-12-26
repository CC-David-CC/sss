"""Draw matched learning and retention curves directly from the audited 30 cells."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .reader_address import SEEDS, audit, controls_pass

INK = "#172c3c"
COLORS = ("#a54221", "#007451", "#3655a2")
PATTERNS = ("4 4", "none", "10 4")


def series(run):
    points = []
    for row in run["rows"]:
        practice, val = [row["scores"][k]["cells"]["familiar"] for k in ("practice", "validation")]
        points.append((row["step"], row["elapsed"], val["stages"][1]["native"][0]/1152,
                       practice["stages"][-1]["exact"]/1536, val["stages"][-1]["strict"]/1152,
                       val["change"]["retained"]/1152 if row["step"] else None))
    return points


def render(runs):
    effects = audit(runs, 10)
    if not all(map(controls_pass, runs)):
        raise ValueError("Check controls before plotting")
    data = {r["design"]["seed"]: series(r) for r in runs if r["design"]["cell"] == "packet_route"}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="728" viewBox="0 0 1080 728" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Packet readers taught where to read</title>',
           '<desc id="desc">Three seeded trajectories showing validation location, practice answers, '
           'complete validation groups and retention across consecutive readings.</desc>',
           '<rect width="1080" height="728" fill="#fafbf9"/>',
           '<g font-family="system-ui,sans-serif" fill="'+INK+'">']

    def label(x, y, value, size=14, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}">{value}</text>')

    label(28, 39, "When location becomes useful", 26, 700)
    label(28, 68, "Packet reader with practice supervision of block four  /  30.45M weights", 15)
    for j, seed in enumerate(SEEDS):
        x = 716+115*j
        out.append(f'<path stroke="{COLORS[j]}" stroke-width="3" stroke-dasharray="{PATTERNS[j]}" '
                   f'd="M{x} 42 h30"/>')
        label(x+36, 47, str(seed), 15, 600)
    for i, name in enumerate(("Validation rows located", "Practice answers correct",
                              "Complete validation groups", "Groups correct at consecutive readings")):
        x, y = 78+524*(i % 2), 130+285*(i//2)
        w, h = 421, 185
        label(x-43, y-22, name, 18, 650)
        for j in range(5):
            yy = y+h*j/4
            out.append(f'<path stroke="#ced8de" d="M{x} {yy} h{w}"/>')
            label(x-9, yy+5, f"{100-25*j}%", 13, anchor="end")
        time = i == 3
        end = 800 if time else 2304
        for j in range(5):
            label(x+w*j/4, y+h+22, str(end*j//4), 13, anchor="middle")
        label(x+w/2, y+h+43, "Seconds through probe" if time else "Updates", 14, 500, "middle")
        for j, seed in enumerate(SEEDS):
            points = []
            for row in data[seed]:
                if row[i+2] is None:
                    continue
                a, b = row[int(time)]/end, row[i+2]
                if not 0 <= a <= 1 or not 0 <= b <= 1:
                    raise ValueError("Out of bounds")
                points.append((x+w*a, y+h*(1-b)))
            path = " ".join(f"{a:.2f},{b:.2f}" for a, b in points)
            out.append(f'<polyline points="{path}" stroke="{COLORS[j]}" stroke-width="2.6" '
                       f'stroke-dasharray="{PATTERNS[j]}" fill="none"/>')
            for a, b in points:
                out.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="{5-j}" fill="{COLORS[j]}"/>')
    label(29, 680, "Final retained groups above shifted supervision, in seed order", 15, 600)
    diff = effects["packet_route minus packet_route_shift"]["delta"]
    label(580, 680, "   /   ".join(f"{x:,} of 1,152" for x in diff), 15)
    label(29, 708, "Each group requires all five views through stop. Elapsed time includes probes and excludes saving and transfer.", 14)
    return "\n".join([*out, "</g></svg>", ""])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("target", type=Path)
    p.add_argument("paths", nargs="+", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    runs = [json.loads(line) for path in a.paths for line in path.read_bytes().splitlines()]
    svg = render(runs)
    if a.check:
        if a.target.read_text() != svg:
            raise ValueError("Plot mismatch")
    else:
        with a.target.open("x") as f:
            f.write(svg)
    print(file_sha256(a.target))


if __name__ == "__main__":
    main()
