"""Render the paired switch diagnostic using only published aggregate observations."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.records import file_sha256
from sss.signed import performance
from sss.suites.ascii_school.precision_path import RATE, SEEDS
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.results_matrix import write

from .long_chart import BLUE, GREEN, INK, SLATE, Chart

SWITCH = {
    "stay": "Stay Q1",
    "ladder": "Q1 to Q2",
    "skip2": "Q1 to Q3",
    "jump": "Q1 to Q4",
}
RULES = {
    "nearest-max": "Nearest / max",
    "nearest-refit": "Nearest / refit",
    "random-max": "Random / max",
    "random-refit": "Random / refit",
}
SHADES = [GREEN, "#b0452b", "#8352ae", BLUE]
COLUMNS = ("before", "converted", "first", "r257", "r258")


def matrix(source, screen):
    names = RULES if screen else SWITCH
    packet = read(source)
    runs = packet["runs"]
    require(
        packet["version"] == "switch-audit-v1"
        and len(runs) == 12
        and len(packet["checks"]) == (3 if screen else 1),
        "Incomplete receipt",
    )
    require(len({r["config"]["implementation"] for r in runs}) == 1, "Version mismatch")
    for seed in SEEDS:
        subset = [r for r in runs if r["seed"] == seed]
        require(
            len(subset) == 4
            and {r["treatment"] for r in subset} == set(names)
            and len({(r["matching"], r["config"]["parent"]) for r in subset}) == 1,
            "Unmatched treatment",
        )
    rows = []
    for k, label in names.items():
        arms = sorted((r for r in runs if r["treatment"] == k), key=lambda r: r["seed"])
        group = []
        for r in arms:
            a, b = r["rounds"]
            require(
                [a["round"], b["round"]] == [257, 258]
                and r["config"]["rate"] == RATE
                and r["config"]["sums"] == "Q4"
                and r["config"]["moments"] == "BF16",
                "Wrong protocol",
            )
            row = {s: r[s]["exact"] for s in COLUMNS[:3]}
            row.update(
                r257=a["exact"],
                r258=b["exact"],
                fresh257=a["fresh"],
                fresh258=b["fresh"],
                familiar258=b["familiar"],
                **b["reference"],
                zeros=b["movement"]["zero"],
            )
            require(
                row["before"] == r["replayed"] == row["retained"] + row["lost"]
                and row["r258"] == row["retained"] + row["gained"],
                "Unreconciled transition",
            )
            group.append(row)
        for i, r in enumerate(
            [*group, {k: sum(x[k] for x in group) for k in group[0]}]
        ):
            n = 2025 if i == 3 else 675
            p = performance(r["r258"], n - r["r258"])
            rows.append(
                dict(
                    treatment=k,
                    label=label,
                    seed="Total" if i == 3 else SEEDS[i],
                    **r,
                    frozen_n=n,
                    fresh_n=n // 675 * 168,
                    net=p["net"],
                    signed=p["normalized"],
                    scale_ratio=mean(
                        arm["rounds"][1]["median_scale"]
                        for arm in (arms if i == 3 else [arms[i]])
                    ),
                )
            )
    return rows


def draw(rows, screen, path):
    total = [r for r in rows if r["seed"] == "Total"]
    title = (
        "Can a different scale protect Q2?"
        if screen
        else "What survives the switch from Q1?"
    )
    c = Chart(
        1120,
        726,
        title,
        "Correct answers on the same 675 questions per seed. Each group combines three seeds, for 2,025 attempts.",
    )
    c.rect(24, 140, 1072, 393, "#f4f7fa", 14)
    c.text(49, 177, "FROZEN ANSWERS", 14, SLATE, 700)
    x = [240, 398, 566, 730, 885]
    for left, label in zip(
        x,
        ("Q1 start", "Converted", "1 update", "64 updates", "128 updates"),
        strict=True,
    ):
        c.text(left + 63, 177, label, 15, SLATE, 700, "middle")
    c.text(1072, 177, "Signed", 14, SLATE, 700, "end")
    for i, (r, color) in enumerate(zip(total, SHADES, strict=True)):
        y = 203 + 80 * i
        c.text(49, y + 26, r["label"], 18, color, 700)
        for left, k in zip(x, COLUMNS, strict=True):
            c.text(left + 63, y + 24, f"{r[k]:,}", 21, INK, 700, "middle")
            c.rect(left, y + 37, 126, 9, "#dce4ee", 3)
            c.rect(left, y + 37, 126 * r[k] / 2025, 9, color, 2)
        c.text(1073, y + 25, f"{r['signed']:+.1f}", 18, INK, 700, "end")
    c.text(35, 571, "Fresh answers at 128 updates", 21, INK, 700)
    c.text(1084, 571, "168 per seed   /   504 total", 16, SLATE, 400, "end")
    for i, (r, color) in enumerate(zip(total, SHADES, strict=True)):
        left = 35 + 269 * i
        c.text(left, 608, r["label"], 16, color, 700)
        c.text(left + 235, 608, str(r["fresh258"]), 18, INK, 700, "end")
        c.rect(left, 622, 235, 13, "#dce4ee", 4)
        c.rect(left, 622, 235 * r["fresh258"] / 504, 13, color, 2)
    c.text(
        35,
        678,
        "Signed score = 100 × (correct − wrong) / attempts. Zero means 50% correct. All paths use a rate of 0.0001375.",
        16,
        SLATE,
    )
    c.text(
        35,
        705,
        "Two rounds after the same Q1 parent per seed. The longer three-stage comparison remains open.",
        16,
        SLATE,
    )
    c.save(path)


def render(src, out, screen=False):
    rows = matrix(src, screen)
    out.mkdir(exist_ok=False)
    draw(rows, screen, out / "scores.svg")
    write(out / "matrix.csv", rows)
    text = [
        "# " + ("Q2 scale and rounding" if screen else "First switch from Q1"),
        "",
        "![Matched diagnostic](scores.svg)",
        "",
        "[All measurements](../fixture-v1/"
        + src.name
        + ") · [Matrix CSV](matrix.csv) · [Study design](../PRECISION-LADDER.md) · [Q2 controls](../TERNARY-SCREEN.md)",
        "",
        "## Frozen and fresh results",
        "",
        "Each row starts with a trained Q1 model. Frozen counts are out of 675 per seed or 2,025 in total. Fresh counts are out of 168 or 504. The fresh questions change between rounds. Within a seed and round, every treatment sees the same questions.",
        "",
        "| Treatment | Seed | Q1 start | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        text.append(
            "| {} | {} | {} | {} | {} | {} | {} | {:+.2f} | {} |".format(
                r["label"],
                r["seed"],
                *(r[k] for k in COLUMNS),
                r["signed"],
                r["fresh258"],
            )
        )
    text.extend(
        [
            "",
            "## What changed from the Q1 start?",
            "",
            "Retained, lost and gained use the same frozen question IDs before training and after 128 updates. Zero weights count matrix entries out of 30,474,240 per seed. Range is the median ratio of the largest representable magnitude in a group to its original Q1 magnitude, averaged across seeds in total rows. The multipliers on stored scales for Q1 through Q4 are 1, 1, 3 and 7.",
            "",
            "| Treatment | Seed | Retained | Lost | Gained | Zero weights | Range |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in rows:
        factor = 1 if screen else [1, 1, 3, 7][list(SWITCH).index(r["treatment"])]
        text.append(
            "| {label} | {seed} | {retained} | {lost} | {gained} | {zeros:,} | {ratio:.4f}× |".format(
                **r, ratio=factor * r["scale_ratio"]
            )
        )
    text.extend(
        [
            "",
            "The original round-256 scores on the training host were 336, 295 and 331. Replaying the same decoded checkpoints on the RTX 3070 produced 333, 295 and 332. Comparisons use that replay throughout. The reason for the small host difference is unresolved.",
            "",
            "Each diagnostic includes three training seeds. Treat the repeated items as dependent. Signed zero means half correct, with no inference about chance performance. The two-round observations do not establish long-run accuracy, equivalence or a ceiling.",
        ]
    )
    (out / "README.md").write_text("\n".join(text) + "\n")
    (out / "manifest.json").write_text(
        json.dumps(
            {p.name: file_sha256(p) for p in [src, *sorted(out.iterdir())]}, indent=2
        )
        + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--screen", action="store_true")
    a = p.parse_args()
    render(a.source, a.out, a.screen)
