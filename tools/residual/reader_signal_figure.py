"""Show both the early handoff and what readers gained on the lessons they practiced."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_signal_contrasts import N, OFFSETS, SEEDS, SIGNALS, SPLITS, START, require


COLUMNS = (
    ("b_returned", "B key", "#9a4414"), ("true_a", "A if given", "#375b8a"),
    ("path", "Path", "#00635a"), ("strict", "All views", "#00635a"),
    ("AA", "A → A", "#5c4a81"), ("AB", "A → B", "#5c4a81"), ("BB", "B → B", "#5c4a81"),
)
NAMES = dict(answer="Answer", trace="+ trace", native="+ routes", both="+ both", shift="+ shifted")


def checked(rows):
    expected = set(product(SEEDS, SPLITS, SIGNALS, OFFSETS))
    cells = {}
    for row in rows:
        tag = int(row["seed"]), row["panel"], row["arm"], int(row["offset"])
        require(tag in expected and int(row["n"]) == N and int(row["step"]) == START+tag[-1],
                "Unregistered or repeated reading")
        expected.remove(tag)
        q = {key: int(row[key]) for key, _, _ in COLUMNS}
        x, y = q["b_returned"], q["true_a"]
        require(all(0 <= v <= N for v in q.values()) and q["strict"] <= q["path"]
                and max(0, x+y-N) <= q["path"] <= min(x, y), "Bad counts or impossible overlap")
        cells[tag] = q
    require(not expected, "Incomplete study")
    for s, p, arm in product(SEEDS, SPLITS, SIGNALS):
        require(cells[s, p, arm, 0] == cells[s, p, "answer", 0], "Unequal starting counts")
    return cells


def plot(rows, panel, offset=8):
    require(panel in SPLITS and offset in OFFSETS, "Unknown panel or reading")
    cells = checked(rows)
    ink, bg = "#163546", "#f9fbfb"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="1238" viewBox="0 0 1150 1238" '
        'role="img" aria-labelledby="title desc">',
        f'<title id="title">Handoff after {offset} composition updates</title>',
        f'<desc id="desc">{panel.capitalize()} development cases. Five lessons per seed. '
        'The first four counts measure the external B to A calls. The last three count complete '
        'native answers to familiar instructions. All bars range from zero to 96.</desc>',
        f'<rect width="1150" height="1238" fill="{bg}"/><g font-family="DejaVu Sans,sans-serif">',
    ]

    def text(x, y, label, size=17, bold=False, color=ink, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(label))}</text>')

    def rect(x, y, w, h, fill):
        svg.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" fill="{fill}"/>')

    text(30, 47, "What changed when the lesson changed?", 34, True)
    text(30, 83, f"{panel.capitalize()} tables   /   {offset} updates after 49,152   /   96 starts per task", 21, True)
    text(30, 120, "Every lesson trains the answer. Add trace labels, correct routes, both, or trace with shifted routes.", 18)
    text(30, 150, "The numbers beside each reader compare correct stopped B keys. Negative means fewer correct.", 18)
    for i, seed in enumerate(SEEDS):
        y = 176+301*i
        rect(26, y, 1098, 1, "#a9bebc")
        text(30, y+33, f"Reader {seed}", 22, True)

        def keys(arm):
            return cells[seed, panel, arm, offset]["b_returned"]

        for x, name, arm in ((389, "routes", "native"), (771, "shifted", "shift")):
            text(x, y+33, f"Both minus {name}  {keys('both')-keys(arm):+d}", 18, True, "#803d16")
        text(30, y+70, "Lesson", 16, True)
        for j, (_, name, color) in enumerate(COLUMNS):
            text(180+136*j, y+70, name, 16, True, color)
        for k, arm in enumerate(SIGNALS):
            base = y+106+38*k
            if arm == "both":
                rect(26, base-24, 1098, 35, "#e1f0ea")
            text(30, base, NAMES[arm], 17, arm == "both")
            for j, (metric, _, color) in enumerate(COLUMNS):
                x = 180+136*j
                count = cells[seed, panel, arm, offset][metric]
                rect(x, base-12, 77, 11, "#d6e1e1")
                rect(x, base-12, 77*count/N, 11, color)
                text(x+110, base, count, 16, True, color, "end")
    rect(26, 1079, 1098, 1, "#a9bebc")
    text(30, 1114, "B → A uses an external caller. A if given tests A at the true key. Path needs two correct calls and stops.", 17)
    text(30, 1146, "All views requires the path on each original and five edits. The three purple columns use a single prompt.", 17)
    text(30, 1178, "Each table contributes twelve starts. Compare the same reader across lessons. Counts include ties.", 17)
    text(30, 1210, "SSS   /   30M packet readers   /   development measurements", 16, True, "#405e64")
    return "\n".join([*svg, "</g></svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("panel", choices=SPLITS)
    cli.add_argument("--offset", type=int, choices=OFFSETS, default=8)
    args = cli.parse_args()
    with args.file.open(newline="") as stream:
        sys.stdout.buffer.write(plot(csv.DictReader(stream), args.panel, args.offset).encode())
