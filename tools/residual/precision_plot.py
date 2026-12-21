"""Offline paired precision trajectories for the completed 48-round screen."""

import sys
from pathlib import Path
from statistics import mean

from .from_parent import cumulative
from .stage_pairs import DOC, read, require


def chart():
    stages = []
    index = {}
    for end in (272, 288, 304):
        stage = [
            read(p)
            for p in sorted((DOC.parent / f"transfer-{end}").glob("stage-*.json"))
        ]
        stages.append(stage)
        for r in cumulative(stages):
            require(not r["missing"], "Missing pair")
            index[r["arm"], r["seed"], end] = r["fresh"]
            index[r["arm"], r["seed"], 256] = r["parent_fresh"]
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 480" role="img"><title>Fresh whole answers and frozen losses across three precision paths</title><rect width="960" height="480" fill="#fafafa"/><g font-family="sans-serif" fill="#15263d" font-size="15">'
    ]

    def label(x, y, t, size=15):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')

    label(34, 40, "What survived a change in precision?", 26)
    label(
        34,
        69,
        "30.48M parameters   /   3 matched seeds   /   16-round windows   /   Q4 gradient sums",
    )
    for i, (key, title) in enumerate(
        [("fresh", "Fresh answers per 168"), ("lost", "Frozen answers lost per round")]
    ):
        left = 78 + 465 * i
        label(left, 119, title, 18)
        for tick in range(0, 101, 20):
            y = 370 - tick * 2.25
            s.append(f'<path d="M{left} {y}h335" stroke="#d6dce4"/>')
            label(left - 36, y + 5, tick, 13)
        for j, end in enumerate([256, 272, 288, 304]):
            if i and not j:
                continue
            label(left + 110 * j - 13, 393, end, 13)
        for col, (arm, name, color) in enumerate(
            [
                ("stay", "Stay Q1", "#006f64"),
                ("jump", "Direct Q4", "#3558bd"),
                ("ladder", "Q2 → Q3 → Q4", "#b24b13"),
            ]
        ):
            coords = []
            for j, end in enumerate([256, 272, 288, 304]):
                if i and not j:
                    continue
                v = (
                    mean(index[arm, k, end] for k in (4201, 4202, 4203))
                    if not i
                    else mean(
                        row[key]
                        for r in stages[j - 1]
                        if r["arm"] == arm
                        for row in r["rounds"]
                    )
                )
                require(0 <= v <= 100, "Outside chart limits")
                x, y = left + 110 * j, 370 - v * 2.25
                coords.append(f"{x},{y}")
                s.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
            s.append(
                f'<polyline points="{" ".join(coords)}" stroke="{color}" fill="none" stroke-width="3" stroke-dasharray="{["none", "8 4", "3 3"][col]}"/>'
            )
            if not i:
                x = 78 + col * 220
                s.append(
                    f'<path d="M{x} 426h34" stroke="{color}" stroke-width="4" stroke-dasharray="{["none", "8 4", "3 3"][col]}"/>'
                )
                label(x + 43, 431, name)
    label(
        34,
        464,
        "Round 256 is the common starting window. Losses count repeated transitions. Lower is better on the right.",
        14,
    )
    return "".join(s) + "</g></svg>"


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x") as f:
        f.write(chart())
