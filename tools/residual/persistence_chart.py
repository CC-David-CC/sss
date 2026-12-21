"""Aggregate repeated gain and loss events across prespecified time windows."""

import csv
import sys
from collections import Counter
from pathlib import Path

from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import require


def summarize(folder, end):
    counts = {s: Counter() for s in SKILLS}
    for n in range(512, end + 1, 64):
        expected = {(str(seed), s) for seed in (4201, 4202, 4203) for s in SKILLS}
        with (folder / f"{n}.csv").open() as f:
            for row in csv.DictReader(f):
                key = (row["seed"], row["skill"])
                require(key in expected and int(row["end"]) == n, "Unexpected record")
                expected.remove(key)
                vals = {
                    k: int(v) for k, v in row.items() if k.startswith(("gain", "loss"))
                }
                for kind in ("gain", "loss"):
                    previous = vals[kind]
                    for lag in (1, 8, 32):
                        through = vals[f"{kind}_through_{lag}"]
                        require(
                            0 <= through <= vals[f"{kind}_at_{lag}"] <= vals[kind]
                            and through <= previous,
                            "Invalid event counts",
                        )
                        previous = through
                counts[key[1]].update(vals)
        require(not expected, "Missing row")
    return counts


def render(counts):
    yield '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 884" font-family="sans-serif" fill="#162741">'
    yield '<rect width="960" height="884" fill="#f7fafc"/><text x="28" y="42" font-size="26" font-weight="bold">After a wrong answer turns correct</text>'
    yield '<text x="28" y="78">32 rounds later</text><text x="210" y="78" fill="#406bb3">Correct again or still correct</text><text x="520" y="78" fill="#007465">Correct throughout</text><text x="815" y="78">Streaks / gains</text>'
    for i, (skill, r) in enumerate(
        sorted(
            counts.items(),
            key=lambda t: t[1]["gain_through_32"] / max(t[1]["gain"], 1),
            reverse=True,
        )
    ):
        y = 111 + i * 36
        n = r["gain"]
        yield f'<text x="28" y="{y}">{skill}</text>'
        for name, offset, color in (
            ("gain_at_32", -14, "#406bb3"),
            ("gain_through_32", -3, "#007465"),
        ):
            yield f'<rect x="210" y="{y + offset}" width="{570 * r[name] / max(n, 1):.2f}" height="9" fill="{color}"/>'
        yield f'<text x="815" y="{y}">{r["gain_through_32"]} / {n}</text>'
    yield '<text x="28" y="870">Frozen panel · Three seeds · Repeated events on the same questions count separately</text></svg>'


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    data = summarize(folder, int(sys.argv[2]))
    print(*render(data), sep="\n")
