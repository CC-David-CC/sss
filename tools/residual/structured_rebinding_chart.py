"""Chart only audited complete pairs from the 7310 practice interventions."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .structured_rebinding import ARMS, BASE, BRANCHES, audit, parents

LABELS = dict(replay="Fixed layout", order="Shuffle rows", binding="Recode values", joint="Both")
COLOR = ("#9d4025", "#006b54", "#5056ad", "#8f3171")
DASH = ("3 5", "none", "11 3", "9 3 2 3")


def points(rows, retained):
    return [((r["elapsed"] if retained else (r["step"]-BASE)//96),
             r["groups_change"]["retained"] if retained else r["groups"]) for r in rows]


def render(data):
    runs = audit(data, parents())
    n = len(runs["continue"])
    seconds = 100*max(int(r["rows"][-1]["elapsed"]//100)+1 for r in data["runs"])
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="740" viewBox="0 0 1120 740" '
           'role="img" aria-labelledby="heading caption">',
           '<title id="heading">Transfer after changing practice at epoch 3072</title>',
           '<desc id="caption">Each branch shows complete families by extra epochs and retained families '
           'by elapsed seconds.</desc>', '<rect width="1120" height="740" fill="#fafbf9"/>',
           '<g font-family="system-ui,sans-serif" fill="#172c3c">']

    def label(x, y, value, size=14, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{value}</text>')

    label(30, 39, "Changing practice after 3,072 epochs", 26, 700)
    label(30, 69, "30.45M packet reader   /   seed 7310   /   the same 768 practice tables", 15)
    for i, arm in enumerate(ARMS[:n]):
        x = 582+243*(i % 2)
        y = 31+29*(i//2)
        out.append(f'<path d="M{x} {y} h34" stroke="{COLOR[i]}" stroke-width="3" stroke-dasharray="{DASH[i]}"/>')
        label(x+44, y+5, LABELS[arm], 15, 600)
    for j, branch in enumerate(BRANCHES):
        x = 75+545*j
        label(x-27, 117, ("Continued teaching", "Answer-only full tuning")[j], 19, 650)
        for k in range(2):
            y, w, h = 163+269*k, 444, 177
            label(x-27, y-16, ("All eight views correct", "Correct at consecutive readings")[k], 15, 550)
            limit = seconds if k else 512
            for t in range(5):
                a, b = x+w*t/4, y+h*t/4
                out.append(f'<path stroke="#ced8de" d="M{x} {b} h{w}"/>')
                label(x-11, b+5, 48-12*t, 13, anchor="end")
                label(a, y+h+22, limit*t//4, 13, anchor="middle")
            label(x+w/2, y+h+43, ("Additional epochs", "Seconds through probe")[k], 14, 500, "middle")
            for i, arm in enumerate(ARMS[:n]):
                coords = [(x+w*t/limit, y+h*(1-v/48)) for t, v in points(runs[branch][arm]["rows"], k)]
                path = " ".join(f"{a:.2f},{b:.2f}" for a, b in coords)
                out.append(f'<polyline points="{path}" stroke="{COLOR[i]}" stroke-width="2.6" '
                           f'stroke-dasharray="{DASH[i]}" fill="none"/>')
                for a, b in coords:
                    out.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="{6-i}" fill="{COLOR[i]}"/>')
    label(31, 696, "Each of 48 development families requires the answer and stop on the original and seven edits.", 15, 550)
    label(31, 721, "Both histories share 768 taught updates. Times include restart and probes. Coincident points overlap.", 14)
    return "\n".join([*out, "</g></svg>", ""])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    svg = render(json.loads(a.path.read_bytes()))
    if a.check:
        if a.target.read_text() != svg:
            raise ValueError("Changed plot")
    else:
        with a.target.open("x") as f:
            f.write(svg)
    print(file_sha256(a.target))


if __name__ == "__main__":
    main()
