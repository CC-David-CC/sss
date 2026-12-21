"""Display a fully paired group of six first-switch rate runs."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.signed import performance
from sss.suites.ascii_school.precision_path import RATE, SEEDS
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.results_matrix import write

from .long_chart import BLUE, INK, SLATE, Chart

NAMES = {
    "jump": "Q1 to Q4",
    "stay": "Stay at Q1",
    "ladder": "Q1 to Q2 with refitted scale",
}
RATES = {"full": 4 * RATE, "quarter": RATE}


def paired(packet, arm):
    raw = packet["runs"]
    require(
        arm in NAMES
        and packet["version"] == "switch-audit-v1"
        and len(packet["checks"]) == 3
        and len(raw) == 6
        and len({r["config"]["implementation"] for r in raw}) == 1,
        "Incomplete comparison",
    )
    rows = []
    for seed in SEEDS:
        runs = [r for r in raw if r["seed"] == seed]
        require(
            len(runs) == 2
            and runs[0]["matching"] == runs[1]["matching"]
            and runs[0]["converted"] == runs[1]["converted"],
            "Unpaired inputs",
        )
        config = []
        for rate, lr in RATES.items():
            candidates = [r for r in runs if r["treatment"] == f"{arm}-{rate}-q4"]
            require(len(candidates) == 1, "Missing or repeated rate")
            r = candidates[0]
            c = dict(r["config"])
            require(
                c.pop("rate") == lr
                and c["seed"] == seed
                and c["arm"] == arm
                and c["sums"] == "Q4"
                and c["q2_rule"] == ("nearest-refit" if arm == "ladder" else None),
                "Wrong treatment",
            )
            config.append(c)
            a, b = r["rounds"]
            require(
                a["round"] == 257
                and b["round"] == 258
                and r["before"]["exact"]
                == b["reference"]["retained"] + b["reference"]["lost"]
                and b["exact"] == b["reference"]["gained"] + b["reference"]["retained"],
                "Unreconciled run",
            )
            rows.append(
                dict(
                    seed=seed,
                    rate=rate,
                    lr=lr,
                    parent=r["before"]["exact"],
                    converted=r["converted"]["exact"],
                    one=r["first"]["exact"],
                    frozen257=a["exact"],
                    frozen258=b["exact"],
                    fresh257=a["fresh"],
                    fresh258=b["fresh"],
                    **b["reference"],
                )
            )
        require(config[0] == config[1], "Rate is not the only treatment")
    for rate, lr in RATES.items():
        rows.append(
            dict(
                seed="Total",
                rate=rate,
                lr=lr,
                **{
                    key: sum(r[key] for r in rows[:6] if r["rate"] == rate)
                    for key in list(rows[0])[3:]
                },
            )
        )
    for row in rows:
        m = 3 if row["seed"] == "Total" else 1
        n = 675 * m
        row.update(
            frozen_n=n,
            fresh_n=168 * m,
            signed=performance(row["frozen258"], n - row["frozen258"])["normalized"],
        )
        require(0 <= row["fresh258"] <= 168 * m, "Fresh panel")
    return rows


def draw(rows, arm, out):
    c = Chart(
        1080,
        646,
        NAMES[arm] + " at two learning rates",
        "Correct answers across three seeds. Both runs start each pair with the same weights and optimizer history.",
    )
    colors = ["#b0452b", BLUE]
    for i, t in enumerate(("Original rate    0.00055", "Quarter rate    0.0001375")):
        left = 46 + 370 * i
        c.rect(left, 138, 16, 16, colors[i], 3)
        c.text(left + 25, 153, t, 17, colors[i], 700)
    c.text(1036, 153, "Q4 gradient sums", 16, SLATE, 400, "end")
    for i, (label, k, n) in enumerate(
        [
            ("After conversion", "converted", 2025),
            ("1 update", "one", 2025),
            ("64 updates", "frozen257", 2025),
            ("128 updates", "frozen258", 2025),
            ("Fresh at 128", "fresh258", 504),
        ]
    ):
        y = 185 + 78 * i
        if i in (0, 4):
            c.rect(25, y - 5, 1030, 72, "#f2f6fa", 9)
        c.text(46, y + 25, label, 18, INK, 700)
        c.text(46, y + 47, f"out of {n:,}", 14, SLATE)
        for j, r in enumerate(rows[-2:]):
            pos = y + 5 + j * 27
            c.rect(261, pos, 674, 20, "#e1e9f1", 3)
            c.rect(261, pos, 674 * r[k] / n, 20, colors[j], 3)
            c.text(1028, pos + 16, r[k], 17, colors[j], 700, "end")
    c.text(
        42,
        604,
        "Frozen questions stay fixed. The last pair of bars uses a separate set of fresh questions.",
        16,
        SLATE,
    )
    c.text(
        42,
        628,
        "This test measures the first two rounds after the switch. Longer-term recovery can differ.",
        16,
        SLATE,
    )
    c.save(out / "scores.svg")


def render(src, arm, out):
    rows = paired(read(src), arm)
    out.mkdir(exist_ok=False)
    draw(rows, arm, out)
    write(out / "matrix.csv", rows)
    lines = [
        "# " + NAMES[arm] + " at two rates",
        "",
        "![Learning rate comparison](scores.svg)",
        "",
        "[Study design](../TRANSFER-RATES.md) · [Counts and retention](matrix.csv) · [Audited aggregates](../fixture-v1/"
        + src.name
        + ")",
        "",
        "| Seed | Rate | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {seed} | {lr} | {converted} | {one} | {frozen257} | {frozen258} | {signed:+.2f} | {fresh258} |".format(
                **row
            )
        )
    lines.extend(
        [
            "",
            "Frozen results use 675 questions per seed. Each fresh panel has 168 questions. Signed points equal 100 times correct minus wrong divided by the number of frozen questions. Zero means half correct.",
            "",
            "## Full rate minus quarter rate",
            "",
            "| Seed | Frozen difference | Fresh difference | Fresh percentage points |",
            "|---|---:|---:|---:|",
        ]
    )
    for full, quarter in zip(rows[::2], rows[1::2], strict=True):
        gap = full["fresh258"] - quarter["fresh258"]
        lines.append(
            f"| {full['seed']} | {full['frozen258'] - quarter['frozen258']:+d} | {gap:+d} | {100 * gap / full['fresh_n']:+.2f} |"
        )
    lines.extend(
        [
            "",
            "The three seeds share evaluation questions. The total percentage-point difference equals the equally weighted mean across seeds. Repeated controls reproduced their previous candidate, optimizer, RNG and answer digests. They count once.",
        ]
    )
    (out / "README.md").write_text("\n".join(lines) + "\n")
    (out / "manifest.json").write_text(
        json.dumps(
            {p.name: file_sha256(p) for p in [src, *sorted(out.iterdir())]}, indent=2
        )
        + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("arm", choices=NAMES)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    render(a.source, a.arm, a.out)
