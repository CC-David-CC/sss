"""Draw the 30M comparison from public aggregate rows only."""

import csv
import sys
from html import escape
from pathlib import Path
from statistics import mean

DEPTHS = ((1, 1), (2, 2), (2, 1))
INK, MUTED = "#152D42", "#496275"
COLORS = ("#006E69", "#4D49AC", "#A24425")
LABELS = ("One pass", "Two passes, train both", "Two passes, train last")


def series(rows):
    grouped = {}
    for row in rows:
        key = tuple(int(row[c]) for c in ("forward", "backward", "round", "seed"))
        if key in grouped or row["qualified"] != "False":
            raise ValueError("Wrong cohort or duplicate")
        grouped[key] = row
    expected = {
        (*d, i, s) for d in DEPTHS for i in (1, 2, 3) for s in (4201, 4202, 4203)
    }
    if grouped.keys() != expected:
        raise ValueError("Incomplete seed pairs")
    out = {}
    for d in DEPTHS:
        for i in (1, 2, 3):
            group = [grouped[*d, i, s] for s in (4201, 4202, 4203)]
            out[d, i] = (
                sum(int(r["frozen_675"]) for r in group),
                sum(int(r["fresh_168"]) for r in group),
                mean(float(r["cumulative_training_s"]) for r in group),
            )
    return out


def chart(rows):
    values = series(rows)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="650" viewBox="0 0 1120 650" role="img">',
        "<title>ASCII School • Three rounds from scratch</title>",
        "<desc>Frozen and fresh whole answers across three seeds, with mean training seconds per run.</desc>",
        '<rect width="1120" height="650" fill="#F6F8FA"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def text(x, y, label, size=17, color=INK, bold=False, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(label))}</text>'
        )

    def line(x1, y1, x2, y2, color="#D8E1E7", width=1):
        svg.append(
            f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'
        )

    text(
        44,
        41,
        "ASCII SCHOOL     /     30.48M     /     A100     /     3 SEEDS",
        16,
        MUTED,
        True,
    )
    text(44, 90, "Does a second pass help after three rounds?", 34, INK, True)
    text(
        44,
        126,
        "Whole answers correct, summed over the same three seeds. Each run used 192 updates.",
        19,
        MUTED,
    )
    for panel, (label, den, limit) in enumerate(
        [("Frozen", 2025, 100), ("Fresh", 504, 25)]
    ):
        x = 44 + 528 * panel
        svg.append(
            f'<rect x="{x}" y="151" width="504" height="290" rx="12" fill="white" stroke="#DFE6EB"/>'
        )
        text(x + 22, 188, label, 21, INK, True)
        text(x + 480, 188, f"out of {den:,}", 17, MUTED, False, "end")
        for low in (0, limit // 2, limit):
            y = 380 - 157 * low / limit
            line(x + 73, y, x + 459, y)
            text(x + 59, y + 5, low, 15, MUTED, False, "end")
        for i in (1, 2, 3):
            text(x + 91 + (i - 1) * 173, 417, f"Round {i}", 16, MUTED, False, "middle")
        for d, color, dash in zip(DEPTHS, COLORS, ("", "8 5", "2 5")):
            series_points = [values[d, i][panel] for i in (1, 2, 3)]
            points = [
                (x + 91 + j * 173, 380 - 157 * v / limit)
                for j, v in enumerate(series_points)
            ]
            xy = " ".join(f"{a},{b}" for a, b in points)
            style = f' stroke-dasharray="{dash}"' if dash else ""
            svg.append(
                f'<polyline points="{xy}" stroke="{color}" stroke-width="3" fill="none"{style}/>'
            )
            for j, ((a, b), v) in enumerate(zip(points, series_points)):
                tie = panel == 0 and j == 2 and d in DEPTHS[:2]
                if tie and d == DEPTHS[1]:
                    continue
                svg.append(
                    f'<circle cx="{a}" cy="{b}" r="5" fill="{INK if tie else color}"/>'
                )
                below = (
                    (d == DEPTHS[1] and j == 0)
                    or (d == DEPTHS[0] and j == 1)
                    or (panel and d == DEPTHS[1] and j == 2)
                )
                if tie:
                    text(a, b - 13, f"{v} each", 16, INK, True, "middle")
                else:
                    text(a, b + (23 if below else -11), v, 16, color, True, "middle")
    for x, title in [
        (44, "Full stack"),
        (539, "Frozen at R3"),
        (749, "Fresh at R3"),
        (1052, "Mean training time"),
    ]:
        text(x, 479, title, 16, MUTED, True, "start" if x == 44 else "end")
    for n, (d, color, label) in enumerate(zip(DEPTHS, COLORS, LABELS)):
        y = 516 + n * 39
        line(44, y - 26, 1076, y - 26)
        text(44, y, label, 18, color, True)
        a, b, c = values[d, 3]
        for x, v in [(539, a), (749, b), (1052, f"{c:.1f} s")]:
            text(x, y, v, 18, INK, True, "end")
    text(
        44,
        632,
        "Axes show observed counts. Times exclude evaluation. Fresh questions change each round.",
        16,
        MUTED,
    )
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    with Path(sys.argv[1]).open(encoding="utf-8") as f:
        print(chart(csv.DictReader(f)), end="")
