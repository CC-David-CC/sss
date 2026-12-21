"""Render the registered end points as a standalone, accessible GitHub graphic."""

import argparse
from html import escape
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school.head_report import link_selectivity
from sss.suites.ascii_school.residual_report import read


def render(report, replay):
    link_selectivity(report, replay)
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" width="1100" height="724" viewBox="0 0 1100 724" aria-labelledby="title description">',
        '<title id="title">Do attention labels improve lookup?</title>',
        '<desc id="description">Three 30M ASCII School models. Exact answers by seed, mass on the right key in head one, and its share among six keys. Single-pass and double-pass conditions have separate controls.</desc>',
        '<rect width="1100" height="724" fill="#fafbf8"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#123344">',
    ]

    def text(x, y, s, size=15, weight=400, color="#123344", anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
        )

    text(
        32,
        38,
        "ASCII SCHOOL     /     30.48M DENSE     /     48 UPDATES",
        14,
        700,
        "#156b64",
    )
    text(32, 84, "Do attention labels improve lookup?", 33, 700)
    text(
        32,
        118,
        "Each seed answered 288 requests across the same 48 tables. Exact answers include the final delimiter.",
        16,
    )
    text(32, 163, "Training condition", 15, 700)
    text(378, 163, "Exact by seed", 15, 700)
    text(561, 163, "Exact out of 864", 15, 700)
    text(808, 163, "Key mass", 15, 700)
    text(960, 163, "Key share", 15, 700)
    text(378, 185, "4201 / 4202 / 4203", 13)
    text(561, 185, "Bars scaled to 60", 13)
    text(808, 185, "All positions", 13)
    text(960, 185, "Six keys only", 13)
    for i, arm in enumerate("ABCDEGHIF"):
        y = 238 + i * 44 + (33 if i >= 6 else 0)
        if i in (0, 6):
            text(32, y - 25, "ONE PASS" if i == 0 else "TWO PASSES", 13, 700, "#156b64")
        runs = sorted(
            [r for r in report["runs"] if r["config"]["arm"] == arm],
            key=lambda r: r["config"]["seed"],
        )
        scores = [r["observations"][-1]["diagnostic"]["exact"] for r in runs]
        # Pass one is the key target for F. I uses the last pass.
        k = 0 if arm == "F" else -1
        heads = [r["passes"][k]["key"] for r in replay if r["arm"] == arm]
        out.append(f'<path d="M32 {y + 12}H1060" stroke="#dde3de"/>')
        text(32, y, arm, 16, 700)
        text(65, y, report["arms"][arm], 15)
        text(378, y, "   /   ".join(map(str, scores)))
        total = sum(scores)
        if total > 60:
            raise ValueError("Increase chart axis")
        color = "#315b9a" if arm in "AH" else ("#a34227" if arm == "G" else "#117169")
        out.append(
            f'<rect x="561" y="{y - 14}" width="165" height="16" rx="4" fill="#e0e8eb"/><rect x="561" y="{y - 14}" width="{total * 2.75}" height="16" rx="4" fill="{color}"/>'
        )
        text(740, y, total, 15, 700)
        for x, name in [(808, "correct"), (960, "share")]:
            text(x, y, f"{100 * mean(h[name][1] for h in heads):.2f}%")
    text(
        32,
        658,
        "Head 1 at the first answer decision. Key mass counts both characters of the requested key.",
        15,
    )
    text(
        32,
        683,
        "Key share divides that mass by attention to all six keys. Equal attention gives 16.67%.",
        15,
    )
    text(
        32,
        708,
        "F uses the first pass for the key. Other conditions show the final pass. These are short transfer tests.",
        14,
        400,
        "#46606b",
    )
    return "\n".join(out + ["</g></svg>"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    with args.output.open("x") as f:
        f.write(
            render(
                read(args.folder / "attention.json"),
                read(args.folder / "selectivity.json"),
            )
            + "\n"
        )
