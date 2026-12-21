"""Plot fresh versus familiar contributions at a scheduled assessment."""

import csv
import sys
from math import ceil, isfinite
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school import SKILLS

from .stage_pairs import SEEDS, require


def render(rows):
    records = {}
    ends = set()
    for r in rows:
        key = r["skill"], int(r["seed"])
        require(
            key not in records and key[0] in SKILLS and key[1] in SEEDS,
            "Invalid record",
        )
        ends.add(int(r["end"]))
        values = [float(r[f"{s}_contribution_pp"]) for s in ("fresh", "familiar")]
        require(all(isfinite(x) and abs(x) <= 5 for x in values), "Bad contribution")
        records[key] = values
    require(
        len(ends) == 1 and len(records) == len(SKILLS) * len(SEEDS), "Incomplete panel"
    )
    data = sorted(
        [
            (skill, *[mean(records[skill, s][i] for s in SEEDS) for i in range(2)])
            for skill in SKILLS
        ],
        key=lambda r: (-r[1], r[0]),
    )
    scale = ceil(10 * max(0.1, max(abs(x) for row in data for x in row[1:]))) / 10

    def pos(x):
        return 437 + 235 * x / scale

    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 930 900" font-family="sans-serif" fill="#152d41">',
        f"<title>Round {ends.pop()} skill contributions to the change in accuracy</title>",
        '<rect width="930" height="900" fill="#f8fbff"/>',
        '<text x="26" y="40" font-size="24" font-weight="bold">Which skills improved overall accuracy?</text>',
        '<text x="26" y="69">Percentage points contributed across three seeds · sorted by fresh gain</text>',
    ]
    for value in (-scale, 0, scale):
        x = pos(value)
        out.append(
            f'<path d="M{x} 111V865" stroke="#b1c0ca"/><text x="{x}" y="100" text-anchor="middle">{value:+.2f}</text>'
        )
    colors = ("#0364a5", "#a34813")
    for i, title in enumerate(("Fresh", "Familiar")):
        out.append(
            f'<text x="{766 + 110 * i}" y="100" fill="{colors[i]}" text-anchor="end">{title}</text>'
        )
    for j, (skill, a, b) in enumerate(data):
        y = 130 + j * 36
        out.append(
            f'<text x="26" y="{y + 5}">{skill}</text><path d="M{pos(a)} {y}H{pos(b)}" stroke="#8697a5" stroke-width="2"/>'
        )
        for i, v in enumerate((a, b)):
            x = pos(v)
            out.append(
                f'<text x="{766 + 110 * i}" y="{y + 5}" text-anchor="end" fill="{colors[i]}">{v:+.3f}</text>'
            )
            out.append(
                f'<circle cx="{x}" cy="{y}" r="6" fill="{colors[i]}"/>'
                if not i
                else f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="{colors[i]}"/>'
            )
    return "\n".join(out + ["</svg>"])


if __name__ == "__main__":
    with Path(sys.argv[1]).open() as src:
        print(render(csv.DictReader(src)))
