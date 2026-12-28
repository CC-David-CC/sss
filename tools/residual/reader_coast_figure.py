"""Optimizer history, handoff accuracy and acquisition on the same starts."""

import argparse
import csv
from html import escape
from itertools import product
from math import isfinite
from pathlib import Path
import sys

from .reader_coast_contrasts import ARMS, N, OFFSETS, SEEDS, SPLITS, START, optimizer_step, require
from .reader_signal_figure import COLUMNS


DISPLAY = ("frozen", "decay", "coast", "answer", "no_first", "reset")
NAMES = ("Frozen", "Decay", "Coast", "Answer", "Clear first", "Reset")


def checked(series, motion):
    positions = set(product(SEEDS, ARMS, OFFSETS))
    require(set(DISPLAY) == set(ARMS), "Unexpected branches")
    movement = {}
    for r in motion:
        seed, arm, t = key = int(r["seed"]), r["arm"], int(r["offset"])
        require(key in positions and int(r["step"]) == START+t
                and int(r["opt_step"]) == optimizer_step(arm, t), "Wrong movement coordinates")
        positions.remove(key)
        ratio = float(r["relative"])
        require(isfinite(ratio) and ratio >= 0 and ((t != 0 and arm != "frozen") or ratio == 0),
                "Invalid relative displacement")
        movement[key] = ratio
    require(not positions, "Missing optimizer reading")
    expected = set(product(SEEDS, SPLITS, ARMS, OFFSETS))
    data = {}
    for r in series:
        seed, panel, arm, t = key = int(r["seed"]), r["panel"], r["arm"], int(r["offset"])
        require(key in expected and int(r["n"]) == N and int(r["step"]) == START+t
                and int(r["opt_step"]) == optimizer_step(arm, t), "Wrong score coordinates")
        expected.remove(key)
        counts = {k: int(r[k]) for k, _, _ in COLUMNS}
        x, y = counts["b_returned"], counts["true_a"]
        require(all(0 <= v <= N for v in counts.values()) and counts["strict"] <= counts["path"]
                and max(0, x+y-N) <= counts["path"] <= min(x, y), "Inconsistent scores")
        data[key] = counts
    require(not expected, "Missing scores")
    for s, p in product(SEEDS, SPLITS):
        initial = data[s, p, "frozen", 0]
        require(all(data[s, p, a, 0] == initial for a in ARMS)
                and all(data[s, p, "frozen", t] == initial for t in OFFSETS), "Changed control")
    return data, movement


def plot(series, motion, panel, offset=8):
    require(panel in SPLITS and offset in OFFSETS, "Unknown panel or update")
    data, movement = checked(series, motion)
    ink = "#173749"
    items = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 1310" width="1160" height="1310" '
        'role="img" aria-labelledby="title desc">',
        f'<title id="title">Keeping a key after {offset} updates</title>',
        f'<desc id="desc">{panel.capitalize()} tables. Rows compare six optimizer conditions on '
        'one reader. Movement is relative to its initial parameter norm. Each bar counts '
        'successes out of 96. All responses require a stop.</desc>',
        '<rect width="1160" height="1310" fill="#fbfdfc"/><g font-family="DejaVu Sans,sans-serif">',
    ]

    def label(x, y, value, size=16, bold=False, color=ink, anchor="start"):
        items.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
                     f'font-weight="{700 if bold else 400}">{escape(str(value))}</text>')

    def rect(x, y, w, h, c):
        items.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" fill="{c}"/>')

    label(25, 45, "What did the optimizer carry over?", 33, True)
    label(25, 83, f"{panel.capitalize()} development tables   /   +{offset} batches   /   96 starts per task", 21, True)
    label(25, 119, "Coast and Decay both receive zero gradients. Coast keeps old moments. Decay clears them.", 18)
    label(25, 150, "The last three rows in each block use current answer gradients. Movement is relative to parent weights.", 18)
    for i, seed in enumerate(SEEDS):
        y = 175+324*i
        rect(24, y, 1112, 1, "#a7c3bd")
        label(25, y+32, f"Reader {seed}", 21, True)
        for x, metric, title in ((377, "b_returned", "B key"), (764, "path", "Path")):
            effect = data[seed, panel, "coast", offset][metric]-data[seed, panel, "decay", offset][metric]
            label(x, y+32, f"Coast minus Decay   /   {title}  {effect:+d}", 16, True)
        label(25, y+72, "Update", 15, True)
        label(140, y+72, "Movement", 15, True)
        for j, (_, name, c) in enumerate(COLUMNS):
            label(258+126*j, y+72, name, 15, True, c)
        for k, (arm, name) in enumerate(zip(DISPLAY, NAMES, strict=True)):
            base = y+106+35*k
            emphasize = arm in ("coast", "decay")
            if emphasize:
                rect(23, base-21, 1114, 32, "#e4f2ef")
            if arm == "answer":
                rect(23, base-22, 1114, 1, "#a7c3bd")
            label(25, base, name, 16, emphasize)
            label(140, base, f"{movement[seed, arm, offset]:.4%}", 15, False, "#47585d")
            for j, (metric, _, color) in enumerate(COLUMNS):
                n = data[seed, panel, arm, offset][metric]
                x = 258+126*j
                rect(x, base-12, 69, 11, "#d5e0e1")
                rect(x, base-12, 69*n/N, 11, color)
                label(x+101, base, n, 16, True, color, "end")
    rect(24, 1147, 1112, 1, "#a7c3bd")
    label(25, 1180, "Frozen skips the step. Answer keeps the optimizer. Clear first clears its first moment. Reset starts AdamW over.", 17)
    label(25, 1213, "B key tests a free response. A if given supplies the true key. Path requires both correct stopped calls.", 17)
    label(25, 1246, "All views requires all six versions. Purple columns check familiar tasks on a single prompt. Movement is rounded.", 17)
    label(25, 1282, "SSS   /   30M packet readers   /   development measurements", 16, True, "#3b6367")
    return "\n".join([*items, "</g></svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("panel", choices=SPLITS)
    parser.add_argument("--offset", type=int, choices=OFFSETS, default=8)
    args = parser.parse_args()

    def read(name):
        with (args.directory/f"coast-{name}.csv").open(newline="") as stream:
            return list(csv.DictReader(stream))

    sys.stdout.buffer.write(plot(read("series"), read("motion"), args.panel, args.offset).encode())
