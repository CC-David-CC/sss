"""Stack uninterrupted and recovered paths on shared 96-start scales."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .reader_prevention_timeline import ARMS, METRICS, N, TIMES, SEEDS, SPLITS, calendar, require

LABELS = {"sham": "No reminders", "early": "Target early", "late": "Target late",
          "swap_early": "Swap early", "swap_late": "Swap late"}
NAMES = dict(zip(METRICS, ("B returns the key", "A given the right key", "Both calls succeed",
                           "All six views succeed", "Native A → A", "Native A → B", "Native B → B"),
                 strict=True))
COLORS = ("#006b62", "#c4551b", "#4d57a6")
STACK = ("protected", "returned", "acquired")


def checked(rows):
    expected = set(product(SEEDS, SPLITS, ARMS, TIMES, METRICS))
    data = {}
    for r in rows:
        seed, p, a, t, m = key = int(r["seed"]), r["panel"], r["arm"], int(r["offset"]), r["metric"]
        require(key in expected and int(r["n"]) == N, "Unexpected coordinates")
        expected.remove(key)
        parts = tuple(int(r[k]) for k in STACK)
        require(min(parts) >= 0 and sum(parts) == int(r["correct"]) <= N
                and sum(parts)+int(r["missing"])+int(r["never"]) == N
                and int(r["dose"]) == calendar(a, t)["dose"], "Incompatible totals")
        data[key] = parts
    require(not expected, "Incomplete history")
    for s, p, a, m in product(SEEDS, SPLITS, ARMS, METRICS):
        initial, returned, new = data[s, p, a, 0, m]
        require(returned == new == 0, "Recovery at zero")
        previous = initial
        for t in TIMES:
            x, y, z = data[s, p, a, t, m]
            require(x <= previous and x+y <= initial and z <= N-initial, "Inconsistent continuity")
            previous = x
    return data


def chart(rows, panel, metric="path"):
    require(panel in SPLITS and metric in METRICS, "Unregistered reading")
    data = checked(rows)
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="920" '
            'viewBox="0 0 1300 920" role="img" aria-labelledby="title desc">',
            f'<title id="title">{NAMES[metric]} on the {panel} panel</title>',
            '<desc id="desc">Each bar counts up to 96 starts. The first section counts successes '
            'at every probe so far. The rest distinguish a return after a lapse from passing '
            'after an initial miss.</desc>',
            '<rect width="1300" height="920" fill="#fcfcf8"/>',
            '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, txt, size=15, heavy=False, ink="#193548", align="start"):
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
                    f'font-weight="{700 if heavy else 400}" fill="{ink}">{escape(str(txt))}</text>')

    def box(x, y, w, h, color):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    label(31, 43, NAMES[metric], 30, True)
    label(1269, 40, f"{panel.title()} development tables   /   96 starts per reader", 16, True, align="end")
    label(32, 78, "Each number counts correct starts. The color shows whether those starts stayed correct at every check.", 17)
    for x, color, note in zip((32, 431, 844), COLORS,
                              ("Passed every check so far", "Passed at first, lost, then back", "Missed at first, correct now"),
                              strict=True):
        box(x, 102, 23, 12, color)
        label(x+34, 114, note)
    label(32, 157, "Composition updates", 16, True)
    for j, t in enumerate(TIMES):
        x = 222+j*132
        label(x+60, 157, f"+{t}", 16, True, align="middle")
        label(x+60, 177, ("Parent", "Early", "Early", "Early end", "Late end", "Off", "Off", "Off")[j],
              13, ink="#486079", align="middle")
    for i, seed in enumerate(SEEDS):
        base = 193+213*i
        box(24, base, 1252, 31, "#deebe9")
        label(32, base+22, f"Reader {seed}", 17, True)
        for q, (arm, title) in enumerate(LABELS.items()):
            y = base+51+34*q
            label(32, y+5, title, 15, arm in ("early", "late"))
            for j, t in enumerate(TIMES):
                vals = data[seed, panel, arm, t, metric]
                x = 223+132*j
                box(x, y-7, 84, 13, "#e4e9ec")
                for n, color in zip(vals, COLORS, strict=True):
                    w = n*84/N
                    box(x, y-7, w, 13, color)
                    x += w
                label(336+132*j, y+5, sum(vals), 15, True, align="end")
    label(32, 858, "Early adds the field loss on updates 1–16. Late adds it on 17–32. All readers then continue without it.", 16)
    label(32, 887, "Target rehearses B keys and A values. Swap rehearses B values and A keys. Bars summarize observed checks only.", 16)
    return "\n".join([*body, "</g></svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("panel", choices=SPLITS)
    parser.add_argument("--metric", default="path", choices=METRICS)
    opts = parser.parse_args()
    with opts.table.open(newline="", encoding="utf-8") as file:
        sys.stdout.write(chart(csv.DictReader(file), opts.panel, opts.metric))
