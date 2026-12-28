"""Draw the eight sampled offsets at equal visual spacing. No interpolation."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_substeps import require
from .reader_switch_timeline import METRICS, N, OFFSETS, PANELS, SEEDS


LABELS = (
    "B ranks the right row first", "B returns a legal key", "B returns the right key and stops",
    "Best of twelve keys is right", "Best key is right and stops", "B returns its value and stops",
    "A returns its value at the true key", "Both calls via the free key",
    "Both via a choice of twelve", "Both via the translated value", "Both with the chosen key flipped",
    "All views via the free key", "All views via a choice of twelve", "All views via the translated value",
)


def checked(rows):
    expected = set(product(SEEDS, PANELS, OFFSETS))
    samples = {}
    for r in rows:
        k = int(r["seed"]), r["panel"], int(r["offset"])
        require(k in expected and int(r["step"]) == 49152+k[2] and int(r["n"]) == N,
                "Unexpected reader, duplicate, clock or denominator")
        expected.remove(k)
        a = {name: int(r[name]) for name in METRICS}
        require(all(0 <= v <= N for v in a.values()) and a["b_returned"] <= a["b_legal"]
                and a["b_returned"] <= a["b_restricted"] <= a["b_ranked"]
                and a["b_restricted"]-a["b_returned"] <= N-a["b_legal"],
                "Invalid single-call result")
        for tag, key in (("direct", "b_returned"), ("restricted", "b_restricted"), ("value", "b_value")):
            first, second = a[key], a["a_value"]
            require(a[tag+"_group"] <= a[tag+"_path"] <= min(first, second)
                    and a[tag+"_path"] >= first+second-N, "Inconsistent two-call result")
        require(a["direct_path"] <= a["restricted_path"]
                and a["direct_group"] <= a["restricted_group"]
                and a["restricted_path"]+a["toggled_path"] <= a["a_value"],
                "Unchanged or opposing calls do not match")
        samples[k] = a
    require(not expected, "Missing reader or offset")
    return samples


def plot(rows, split):
    require(split in PANELS, "Invalid panel")
    samples = checked(rows)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="1520" viewBox="0 0 1150 1520"'
           ' role="img" aria-labelledby="title desc">',
           '<title id="title">The first 3,072 updates after switching to composition</title>',
           '<desc id="desc">'+split.capitalize()+' development tables. Three packet readers, eight sampled updates.'
           ' Longer bars indicate more matches among 96 original starts.'
           ' The last three rows require the original and all five edits.</desc>',
           '<rect width="1150" height="1520" fill="white"/><g font-family="DejaVu Sans,sans-serif">']

    def label(x, y, text, size=15, bold=False, color="#193748", anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def rect(x, y, width, height, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{width:.3f}" height="{height}" fill="{color}"/>')

    label(24, 42, "When does the key stop working?", 31, True)
    label(24, 74, split.capitalize()+" development tables   /   96 starts per reader   /   B followed by A", 19, True)
    label(24, 106, "Columns show extra composition updates after 49,152. Time between observations varies.", 17)
    label(24, 132, "B chooses the intermediate key. A is checked separately at the true key. A path needs both answers and stops.", 17)
    for i, seed in enumerate(SEEDS):
        top = 158+i*420
        rect(24, top, 1104, 2, "#8eaab5")
        label(24, top+29, "Packet reader "+str(seed), 18, True)
        for c, off in enumerate(OFFSETS):
            label(358+c*98, top+29, f"+{off:,}", 16, True, anchor="middle")
        for j, (metric, title) in enumerate(zip(METRICS, LABELS, strict=True)):
            y = top+55+25*j+7*(j >= 7)+7*(j >= 11)
            if j in (7, 11):
                rect(24, y-21, 1104, 1, "#cdd9dc")
            color = "#2c5b8c" if j < 7 else "#036757" if j != 10 else "#904815"
            label(24, y, title, 15, j in (2, 7, 11), color)
            for c, off in enumerate(OFFSETS):
                n = samples[seed, split, off][metric]
                left = 316+c*98
                rect(left, y-11, 54, 11, "#e5edef")
                rect(left, y-11, 54*n/N, 11, color)
                label(left+82, y, n, 15, True, color, "end")
    rect(24, 1418, 1104, 2, "#8eaab5")
    label(24, 1443, "Each panel uses the same eight tables at all readings. All views means the original and five edits.", 16)
    label(24, 1471, "The free decoder chooses among 32 symbols. The restricted decoder chooses among twelve keys and regenerates its stop.", 16)
    label(24, 1499, "The orange control flips the low bit of the accepted key. A caller supplies the order of the two questions.", 16)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scores", type=Path)
    cli.add_argument("panel", choices=PANELS)
    args = cli.parse_args()
    with args.scores.open(encoding="utf-8", newline="") as stream:
        sys.stdout.write(plot(csv.DictReader(stream), args.panel))
