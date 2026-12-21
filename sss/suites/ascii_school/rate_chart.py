"""Learning and retention on the same scale of exposure across six rates."""

import csv
from pathlib import Path
from statistics import mean
from .rate_report import MODES


def chart(folder):
    with (folder / "summary.csv").open() as f:
        data = list(csv.DictReader(f))
    groups = [[r for r in data if r["mode"] == mode] for mode in MODES]
    if any([int(r["seed"]) for r in g] != [4201, 4202, 4203] for g in groups):
        raise ValueError("Incomplete rate experiment")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="790" viewBox="0 0 1120 790" font-family="DejaVu Sans,sans-serif"><title>Learning rate and answer stability</title><rect width="1120" height="790" fill="#f5f9fc" rx="16"/>'
    ]

    def label(x, y, t, size=17, color="#14374c", weight=400, anchor="start"):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{t}</text>'
        )

    label(
        36,
        40,
        "ASCII SCHOOL    /    THREE SEEDS    /    ROUNDS 257–272",
        17,
        "#006d65",
        700,
    )
    label(36, 87, "What happens when the learning rate falls?", 35, weight=700)
    label(
        36,
        125,
        "Dots are individual seeds. Lines connect averages. Each panel has its own vertical scale.",
        19,
    )
    for j, (key, title, color) in enumerate(
        [
            ("last", "Final exact / 675", "#006d65"),
            ("always", "Correct all 16 rounds / 675", "#224c8d"),
            ("mean_fresh", "Mean fresh exact / 168", "#803f93"),
            ("mean_lost", "Mean lost per round", "#ac4819"),
        ]
    ):
        x = 38 + 550 * (j % 2)
        y = 177 + 285 * (j // 2)
        label(x, y, title, 21, color, 700)
        values = [[float(r[key]) for r in g] for g in groups]
        lo = min(map(min, values))
        hi = max(map(max, values))

        def cy(v):
            return y + 195 - (v - lo) * 140 / max(1, hi - lo)

        pts = []
        for i, vs in enumerate(values):
            cx = x + 51 + i * 84
            for n, v in enumerate(vs):
                lines.append(
                    f'<circle cx="{cx + (n - 1) * 6}" cy="{cy(v)}" r="4" fill="{color}" opacity=".45"/>'
                )
            pts.append(f"{cx},{cy(mean(vs))}")
            label(cx, cy(mean(vs)) - 12, f"{mean(vs):.1f}", 16, color, 700, "middle")
            label(
                cx,
                y + 225,
                ["2×", "1×", "1/2", "1/4", "1/8", "1/16"][i],
                16,
                anchor="middle",
            )
        lines.append(
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.8"/>'
        )
    label(
        38,
        748,
        "Original rate 0.00055. All runs began at the same checkpoint within each seed and used balanced practice.",
        17,
    )
    label(
        38,
        774,
        "The fresh panel changes every round. Lost counts use the previous round on the fixed panel.",
        16,
    )
    lines.append("</svg>")
    (folder / "comparison.svg").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    chart(Path("docs/benchmarks/rates"))
