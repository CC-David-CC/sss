"""Draw the complete B→A history and the overlap across continued practice."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_substeps import require

SEEDS = (7612, 7613, 7614)
ARCHES = ("packet", "sequence")
SPLITS = ("fresh", "validation")
METHODS = ("native", "26_free", "30_free")
LABELS = ("One request", "Via value", "Via key")
COLORS = ("#415475", "#007064", "#994916")


def dataset(rows):
    """Validate each plotted value, both transitions and their shared middle reading."""
    slots = set(product(SEEDS, ARCHES, SPLITS, METHODS))
    data = {}
    for r in rows:
        if r["family"] != "omitted" or r["method"] not in METHODS or r["panel"] == "practice":
            continue
        key = int(r["seed"]), r["arch"], r["panel"], r["method"]
        require(key in slots, "Unexpected or duplicate reading")
        slots.remove(key)
        values = {k: int(v) for k, v in r.items()
                  if k not in ("seed", "arch", "panel", "family", "method")}
        require(values["n"] == 576 and values["threshold"] == 519, "Wrong group count")
        point = [values[k] for k in ("anchor", "middle", "end")]
        require(all(0 <= v <= 576 for v in point), "Out of range")
        for j, prefix in enumerate(("first_", "last_")):
            kept, gained, lost = (values[prefix+k] for k in ("kept", "gained", "lost"))
            require(min(kept, gained, lost) >= 0 and kept+gained+lost <= 576
                    and (kept+lost, kept+gained) == tuple(point[j:j+2])
                    and values[prefix+"pass"] == int(kept >= 519), "Mismatched transition")
        left, right = values["first_kept"], values["last_kept"]
        lo, hi = max(0, left+right-point[1]), min(left, right)
        require(lo == values["all_min"] and hi == values["all_max"]
                and values["all_confirmed"] == int(lo >= 519), "Invalid three-reading overlap")
        data[key] = point+[left, right, lo, hi]
    require(not slots, "Missing reader")
    return data


def plot(rows, split):
    data = dataset(rows)
    require(split in SPLITS, "Wrong development panel")
    caption = split.capitalize()+" tables · B followed by A · 576 starts per reader"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1170" height="1030" viewBox="0 0 1170 1030"'
           ' role="img" aria-labelledby="title description">',
           '<title id="title">Which complete groups survived continued practice?</title>',
           f'<desc id="description">{caption}. Every packet and sequence reader at the same number of '
           'updates. Three methods, three scores and two measured overlaps per reader. '
           'The last column bounds the intersection across all three readings.</desc>',
           '<rect width="1170" height="1030" fill="#fff"/><g font-family="DejaVu Sans,sans-serif">']

    def text(x, y, value, size=15, bold=False, color="#173744", anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}" fill="{color}">{escape(str(value))}</text>')

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}"/>')

    text(30, 48, "Which complete groups survived continued practice?", 32, True)
    text(30, 83, caption, 19)
    text(30, 120, "A group passes when the reader gets the original and five edits right, including stops.", 17)
    text(30, 148, "Via value and Via key use a caller to choose the next question. Both calls have to succeed on every view.", 17)
    rect(26, 172, 1118, 2, "#bacbcf")
    text(34, 204, "Reader", 16, True)
    text(155, 204, "Method", 16, True)
    text(490, 204, "Complete groups at each update", 16, True, anchor="middle")
    text(833, 204, "Kept across readings", 16, True, anchor="middle")
    text(1067, 204, "All three", 16, True, anchor="middle")
    for j, label in enumerate(("49,152", "61,440", "73,728", "First pair", "Last pair")):
        text(345+j*140, 232, label, 15, anchor="middle")
    text(1067, 232, "Lower–upper", 15, anchor="middle")
    for i, (arch, seed) in enumerate(product(ARCHES, SEEDS)):
        y = 252+109*i
        if i % 2 == 0:
            rect(26, y-8, 1118, 105, "#f1f5f6")
        text(34, y+28, arch.capitalize(), 16, True)
        text(34, y+53, seed, 16)
        for j, (method, label, color) in enumerate(zip(METHODS, LABELS, COLORS, strict=True)):
            scores = data[seed, arch, split, method]
            row = y+16+j*32
            text(155, row, label, 15, True, color)
            for k, n in enumerate(scores[:5]):
                x = 285+k*140
                rect(x, row-12, 81, 12, "#dbe5e7")
                rect(x, row-12, n/576*81, 12, color)
                if k >= 3:
                    rect(x+81*519/576, row-15, 1, 18, "#132d39")
                text(x+120, row, n, 15, True, color, "end")
            low, high = scores[-2:]
            text(1067, row, f"{low}–{high}" if low != high else low, 15, True, color, "middle")
    rect(26, 913, 1118, 2, "#bacbcf")
    text(30, 943, "First pair spans 49,152 to 61,440 updates. Last pair spans 61,440 to 73,728. The marks show 519 of 576 (90%).", 16)
    text(30, 974, "Each pair counts the same starts passing twice. The final range uses the two overlaps and the middle score.", 16)
    text(30, 1005, "A lower bound of 519 on both panels would establish that at least 90% passed at all three readings.", 16)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("panel", choices=SPLITS)
    args = cli.parse_args()
    with args.source.open(encoding="utf-8", newline="") as stream:
        sys.stdout.write(plot(csv.DictReader(stream), args.panel))
