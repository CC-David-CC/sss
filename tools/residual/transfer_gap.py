"""Rank fresh misses against the familiar practice panel, using matched windows."""

import csv
import math
import sys
from statistics import mean

from .skill_trends import SEEDS, SKILLS, require


def compare(rows):
    d = {}
    ends = set()
    for r in rows:
        k, s = r["skill"], int(r["seed"])
        end = int(r["end"])
        ends.add(end)
        require(
            end - int(r["start"]) == 383 and (k, s) not in d,
            "Duplicate or short window",
        )
        hits = []
        for split in ("fresh", "familiar"):
            n = int(r[split + "_attempts"])
            h = int(r[split + "_hits"])
            require(n == 3072 and 0 <= h <= n, "Invalid coverage")
            hits.append(h)
        speed = float(r["fresh_per_1000s"])
        require(math.isfinite(speed), "Bad slope")
        d[k, s] = (*hits, speed)
    require(
        len(ends) == 1 and set(d) == {(k, s) for k in SKILLS for s in SEEDS},
        "Mismatched panels",
    )
    out = []
    for k in sorted(SKILLS):
        fresh, practice, slopes = zip(*(d[k, s] for s in SEEDS), strict=True)
        out.append(
            dict(
                skill=k,
                missed=9216 - sum(fresh),
                fresh_pct=sum(fresh) * 100 / 9216,
                familiar_pct=sum(practice) * 100 / 9216,
                mean_slope=mean(slopes),
                **{f"slope_{s}": v for s, v in zip(SEEDS, slopes, strict=True)},
            )
        )
    return sorted(out, key=lambda r: -r["missed"])


def chart(rows, end):
    total = sum(r["missed"] for r in rows)
    share = sum(r["missed"] for r in rows[:5]) / total if total else 0
    yield '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 900" font-family="sans-serif" font-size="15" fill="#172843">'
    yield '<rect width="960" height="900" fill="#f6f8fb"/>'
    yield f'<text x="30" y="43" font-size="26" font-weight="bold">Five skills account for {share:.1%} of fresh misses</text>'
    yield f'<text x="30" y="73">30M dense · rounds {end - 383}–{end} · three seeds · 9,216 attempts per skill per panel</text>'
    yield '<text x="30" y="111">Skill</text><text x="170" y="111" fill="#006957">Fresh accuracy</text><text x="352" y="111" fill="#7743a1">Familiar accuracy</text><text x="612" y="111">Fresh</text><text x="708" y="111">Familiar</text><text x="845" y="111">Slope</text>'
    for i, r in enumerate(rows):
        y = 140 + i * 34
        yield f'<text x="30" y="{y}">{r["skill"]}</text>'
        for col, color, x, offset in (
            ("fresh_pct", "#007563", 612, -12),
            ("familiar_pct", "#7743a1", 708, -2),
        ):
            yield f'<rect x="170" y="{y + offset}" width="{4.2 * r[col]:.2f}" height="8" fill="{color}"/><text x="{x}" y="{y}">{r[col]:.1f}%</text>'
        yield f'<text x="845" y="{y}">{r["mean_slope"]:+.3f}</text>'
    yield '<text x="30" y="858">Slope measures change in fresh answers out of eight per 1,000 runner seconds, averaged across seeds.</text>'
    yield '<text x="30" y="883">Repeated observations are dependent. Familiar items come from the practice bank.</text></svg>'


if __name__ == "__main__":
    data = list(csv.DictReader(sys.stdin))
    rows = compare(data)
    if sys.argv[1:] == ["svg"]:
        print(*chart(rows, int(data[0]["end"])), sep="\n")
    else:
        w = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
