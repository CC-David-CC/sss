"""Rebuild the E2 key-shift figure from the public paired counts and fixed banks."""

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import publish
from .online import ROOT
from .shift_match import BANKS, PANELS, POLICIES, READ, SEEDS
from .shift_reference import reference


REPORT = ROOT/"E2-SHIFT"
INK, GRAY, LIGHT = "#152f43", "#486173", "#dfe7eb"
GOLD, GREEN = "#9f440d", "#006965"
BAR = "#8fa6b7"


def totals(pair, n):
    keys = ["both", "left_only", "right_only", "neither"]
    need(set(pair) == set(keys) and all(type(v) is int and v >= 0 for v in pair.values())
         and sum(pair.values()) == n, "Incomplete pairing")
    return pair["both"]+pair["left_only"], pair["both"]+pair["right_only"]


def verify(ref, data):
    need(ref == reference(), "Changed reference tables or counts")
    need(data["design"] == "E2-shift-match-v1" and data["policies"] == POLICIES
         and data["banks"] == BANKS, "Different comparison")
    grid = {(r["panel"], r["step"], r["seed"]): r for r in data["rows"]}
    need(set(grid) == {(p, t, s) for p in PANELS for t in READ for s in SEEDS}
         and len(data["rows"]) == len(grid), "Need all twelve cells exactly once")
    for (panel, step, seed), row in grid.items():
        rule = ref[panel]["BA"]
        n = row["n"]
        need(n == rule["n"] == 576 and row["tables"] == rule["tables"] == 48, "Wrong denominator")
        exact, actual = row["exact_turnover"], row["observed_turnover"]
        need(totals(exact, n) == tuple(rule["hits"][:2]) and exact["both"] == 0, "Bad exact overlap")
        counts = totals(actual, n)
        changes = row["changed_ending"]
        need(type(changes) is int and n-actual["neither"]-actual["both"] <= changes <= n-actual["both"],
             "Inconsistent answer changes")
        for delta, label in enumerate(("plain", "shifted")):
            cell = row[label]
            pair = cell["exact_vs_observed"]
            need(totals(pair, n) == (rule["hits"][delta], counts[delta]), "Bad same-key counts")
            matches, tables = cell["same_ending"], cell["tables_with_hit_mismatch"]
            need(type(matches) is int and pair["both"] <= matches <= pair["both"]+pair["neither"],
                 "Inconsistent ending agreement")
            errors = pair["left_only"]+pair["right_only"]
            need(type(tables) is int and tables <= min(48, errors) and 12*tables >= errors,
                 "Inconsistent table count")
        need(n-changes <= 2*n-row["plain"]["same_ending"]-row["shifted"]["same_ending"],
             "Reversed answers must change")
    return grid


def chart(ref, data):
    grid = verify(ref, data)
    art = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="852" viewBox="0 0 1100 852"',
           ' role="img" aria-labelledby="title description">',
           '<title id="title">Which correct answers survive a change of key?</title>',
           '<desc id="description">The two charts count correct BA answers from exactly executing AB',
           ' at each cyclic key offset. The table pairs actual online responses at offsets zero and one',
           ' by table and starting key, for three readers and two checkpoints per panel.</desc>',
           '<rect width="1100" height="852" fill="#ffffff"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def box(x, y, w, h, color, radius=0):
        art.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    def text(x, y, message, size=15, color=INK, weight=400, align="start"):
        art.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}"'
                   f' text-anchor="{align}">{escape(str(message))}</text>')

    text(40, 36, "SSS    /    E2      •      TWO-STEP REQUESTS", 13, GREEN, 700)
    text(40, 80, "Which right answers survive a change of key?", 34, INK, 700)
    text(40, 112, "Request B then A. Run A then B. Add a fixed offset to the first result before the second lookup.", 18)
    text(40, 155, "Exact table calculation", 22, INK, 700)
    text(40, 182, "Correct answers to the original question out of 576. Each starting key on each table counts in exactly one bar.", 16, GRAY)
    for i, panel in enumerate(PANELS):
        left = 40+i*524
        box(left, 202, 496, 233, "#f3f6f8", 8)
        hits = ref[panel]["BA"]["hits"]
        text(left+20, 234, panel.capitalize(), 18, INK, 700)
        text(left+475, 234, "48 tables  ×  12 keys", 14, GRAY, 400, "end")
        box(left+16, 374, 463, 1, GRAY)
        for d, value in enumerate(hits):
            height = round(112*value/80, 1)
            need(0 <= height <= 112, "Rescale the reference panel")
            color = (GREEN, GOLD)[d] if d <= 1 else BAR
            x = left+38+d*38
            box(x-12, 374-height, 24, height, color, 2)
            text(x, 365-height, value, 15, color if d <= 1 else INK, 700, "middle")
            text(x, 397, f"+{d}" if d else "0", 14, color if d <= 1 else GRAY, 700, "middle")
        text(left+247, 421, "Offset to the intermediate key, modulo 12", 13, GRAY, 400, "middle")

    text(40, 484, "Recorded reader answers", 22, INK, 700)
    text(40, 511, "For each set of 576 identical questions, count which answers are correct before and after a one-key shift.", 16, GRAY)
    headings = ("Panel", "Updates", "Reader", "Only at 0", "Only at +1", "Both", "Neither", "Changed")
    xx = (52, 307, 407, 553, 696, 781, 914, 1048)
    for i, (x, col) in enumerate(zip(xx, headings)):
        text(x, 551, col, 14, {3: GREEN, 4: GOLD}.get(i, GRAY), 700, "end" if i else "start")
    y = 558
    for panel in PANELS:
        for step in READ:
            seen = {}
            for seed in SEEDS:
                obs = grid[panel, step, seed]
                p = obs["observed_turnover"]
                key = (p["left_only"], p["right_only"], p["both"], p["neither"], obs["changed_ending"])
                seen.setdefault(key, []).append(seed)
            need(len(seen) == 1, "Use a separate row per reader when counts differ")
            values, = seen
            box(40, y, 1020, 1, LIGHT)
            for i, (x, v) in enumerate(zip(xx, (panel.capitalize(), f"{step:,}", "Each", *values))):
                text(x, y+28, v, 16, {3: GREEN, 4: GOLD}.get(i, INK), 700 if i in (3, 4, 5) else 400,
                     "end" if i else "start")
            y += 41
    box(40, y, 1020, 1, LIGHT)
    text(40, 757, "Each row applies separately to readers 7612, 7613 and 7614. Changed counts all different endings, including mistakes.", 15)
    text(40, 784, "Only 0 and +1 were tested on the models. Other offsets are exact table calculations. The same tables recur across runs.", 15)
    text(40, 818, "Original requests only    •    Both operations and a correct stop are required for a successful path.", 14, GRAY)
    return ("\n".join(art+["</g>", "</svg>"])+"\n").encode()


def rebuild(folder=REPORT):
    return chart(*(json.loads((folder/name).read_bytes()) for name in ("reference.json", "join.json")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Write to a new SVG file")
    args = parser.parse_args()
    print(publish(args.out, rebuild()))


if __name__ == "__main__":
    main()
