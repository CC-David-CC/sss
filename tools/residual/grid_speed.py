"""Descriptive short-run acquisition, never used to qualify a candidate."""

import csv
import math
import sys
from pathlib import Path
from statistics import mean

from .grid_screen import SEEDS, plan_sizes, require, write


def summarize(rows):
    cells = {}
    for r in rows:
        key = (r["mode"], float(r["peak_rate"]), int(r["seed"]))
        cells.setdefault(key, []).append(r)
    for _, _, mode, rate in plan_sizes():
        seeds = []
        for seed in SEEDS:
            g = cells.pop((mode, rate, seed), [])
            if not g:
                continue
            require(
                [int(r["round"]) for r in g] == list(range(1, 9)), "Incomplete cell"
            )
            prev = 0
            for r in g:
                t = float(r["seconds"])
                require(
                    prev < t and math.isfinite(t) and 0 <= int(r["fresh"]) <= 168,
                    "Invalid measurement",
                )
                prev = t
            early = mean(int(r["fresh"]) for r in g[:4])
            late = mean(int(r["fresh"]) for r in g[4:])
            # Separation of the two window centres, using recorded training seconds.
            duration = mean(float(r["seconds"]) for r in g[4:]) - mean(
                float(r["seconds"]) for r in g[:4]
            )
            lost = sum(int(r["lost"]) for r in g[4:])
            exposure = lost + sum(int(r["retained"]) for r in g[4:])
            seeds.append(
                {
                    "early": early,
                    "late": late,
                    "seconds": t,
                    "gain_minute": 60 * (late - early) / duration,
                    "exposure": exposure,
                    "lost": lost,
                }
            )
        row = {"mode": mode, "rate": rate, "seeds": len(seeds)}
        for k in ("early", "late", "seconds", "gain_minute", "exposure", "lost"):
            row[k] = mean(s[k] for s in seeds) if len(seeds) == 3 else None
        yield row
    require(not cells, "Unexpected configuration")


def chart(rows):
    rates = sorted({r["rate"] for r in rows})
    modes = sorted({r["mode"] for r in rows})
    require(len(modes) == 8 and len(rates) == 11, "Unexpected plan")
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="705" viewBox="0 0 1080 705" role="img" aria-label="Early fresh answers by precision and learning rate"><rect width="100%" height="100%" fill="#0e1d30"/><g font-family="sans-serif" fill="#eef6ff">'
    ]

    def label(x, y, title, size=16):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}">{title}</text>')

    label(32, 46, "Early learning across 88 precision and rate settings", 29)
    label(
        32,
        82,
        "7.90M parameters   /   Q4 gradient sums   /   3 seeds   /   8 rounds",
        17,
    )
    label(32, 118, "Peak rate")
    for i in range(8):
        label(184 + 111 * i, 118, f"Q{i + 1}")
    for j, rate in enumerate(rates):
        label(32, 158 + 43 * j, f"{rate:.8g}")
    for r in rows:
        x = 156 + 111 * modes.index(r["mode"])
        y = 129 + 43 * rates.index(r["rate"])
        value = r["late"]
        color = (
            "#27374a"
            if value is None
            else f"rgb(15,{min(122, 48 + int(value * 5))},103)"
        )
        parts.append(
            f'<rect x="{x}" y="{y}" width="106" height="39" rx="5" fill="{color}"/>'
        )
        label(x + 29, y + 26, "pending" if value is None else f"{value:.2f}")
    label(
        32,
        637,
        "Mean fresh exact answers out of 168 in rounds 5–8. Brighter cells indicate more correct answers.",
    )
    label(
        32,
        668,
        "The skill-aware constant averages 12.00. Early scores alone cannot establish mastery or a ceiling.",
    )
    return "".join(parts) + "</g></svg>"


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with (folder / "rounds.csv").open() as f:
        rows = list(summarize(csv.DictReader(f)))
    image = chart(rows)
    require(
        not (folder / "speed.csv").exists() and not (folder / "screen.svg").exists(),
        "New outputs only",
    )
    write(folder / "speed.csv", rows)
    (folder / "screen.svg").write_text(image)
