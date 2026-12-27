"""Compare field choice, stable answers and supplied composition on the P4 series."""

import argparse
from dataclasses import dataclass
import json
from xml.sax.saxutils import escape

from .reader_substeps import CONFLICTS, require
from .reader_substeps_field_pairs import EARLY, HORIZONS, cell, reconcile, report as check_pairs
from .reader_substeps_long import ROOT, SEEDS, load, milestones

FRESH, REPLAY, PRACTICE = (CONFLICTS[p] for p in ("fresh", "validation", "practice"))
FIRST, INTERVAL, PATHS = 15360, 3072, 576
INK, MUTED, RULE = "#152e43", "#475f70", "#cbd7dc"
FIT, NOW, KEPT, LOST = "#6c5b8a", "#2663ad", "#007563", "#aa4527"


@dataclass(frozen=True)
class Point:
    step: int
    practice: int
    strict: int
    kept: int
    replay: int
    loop: int
    native: int

    def passes(self):
        return 10*self.kept >= 9*FRESH and 10*self.replay >= 9*REPLAY


def point(block):
    row, = block["rows"]
    data = row["scores"]
    for panel, total in CONFLICTS.items():
        current = cell(data, panel)
        prior = cell(block["boundary"], panel)["membership"]
        counts = current["membership"]
        require(prior["n"] == counts["n"] == current["n"] == total
                and all(type(value) is int for value in (prior["strict"], counts["strict"], current["both"]))
                and counts["strict"] <= current["both"] <= total, "Different field population")
        reconcile(current["change"], prior["strict"], counts["strict"], total)
    selected = cell(data, "fresh")
    fresh = data["fresh"]
    loop = fresh["reuse"]["30"]["free"]["omitted"]["membership"]
    native = fresh["native"]["cells"]["omitted"]["membership"]
    require(loop["n"] == native["n"] == PATHS, "Different BA population")
    return Point(row["step"], cell(data, "practice")["both"], selected["membership"]["strict"],
                 selected["change"]["retained"], cell(data, "validation")["change"]["retained"],
                 loop["strict"], native["strict"])


def prepare(blocks, pairs, end):
    """Use the registered checkpoints and reconcile every intersection before drawing."""
    require(end in HORIZONS and set(blocks) == set(SEEDS), "Unregistered field comparison")
    curves = {}
    for seed in SEEDS:
        rows = tuple(point(b) for b in blocks[seed])
        require(tuple(r.step for r in rows) == tuple(range(FIRST, end+1, INTERVAL))
                and all(b["design"]["seed"] == seed for b in blocks[seed]), "Incomplete field history")
        milestones([(r.step, r.practice, r.strict, r.kept, r.replay) for r in rows])
        require(all(type(n) is int and 0 <= n <= PATHS for r in rows for n in (r.loop, r.native)),
                "Invalid two-read count")
        curves[seed] = rows
    check_pairs(blocks, pairs)
    return curves


def draw(blocks, pairs, end):
    curves = prepare(blocks, pairs, end)
    passes = sum(v[-1].passes() for v in curves.values())
    title = "Did the same answers survive more practice?"
    description = (f"Three 30M packet readers after {end:,} updates. Each practiced one field at a time. "
                   "Each line connects measured checkpoints. The practice and fresh panels have different criteria. "
                   + " ".join(f"Seed {s} retained {v[-1].kept} of {FRESH:,} fresh conflicts. "
                              f"Of {PATHS} B then A groups, the supplied loop solved {v[-1].loop} "
                              f"and the direct request solved {v[-1].native}." for s, v in curves.items()))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1280" viewBox="0 0 1440 1280"'
        ' role="img" aria-labelledby="heading description">',
        f'<title id="heading">{escape(title)}</title><desc id="description">{escape(description)}</desc>',
        '<rect width="1440" height="1280" fill="#ffffff"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#152e43">',
    ]

    def text(x, y, label, size=17, fill=INK, bold=False, align="start"):
        weight = ' font-weight="bold"' if bold else ''
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{align}"'
                   f'{weight}>{escape(str(label))}</text>')

    def path(d, fill=RULE, width=1, dash=""):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{width}"'
                   f' stroke-linejoin="round"{pattern}/>')

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def mark(x, y, i):
        if i == 0:
            rect(x-4, y-4, 8, 8, FIT)
        elif i == 1:
            svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="white" stroke="{NOW}" stroke-width="2.5"/>')
        else:
            svg.append(f'<path d="M{x} {y-4}l4 4 -4 4 -4 -4Z" fill="{KEPT}"/>')

    rect(0, 0, 1440, 8, KEPT)
    text(52, 50, "SSS    /    30M PACKET READERS     ·     ISOLATED FIELD PRACTICE", 16, KEPT, True)
    status = "INTERIM" if end < HORIZONS[-1] else "FINAL CHECKPOINT"
    text(1388, 50, f"{status}    /    {end:,} UPDATES", 16, MUTED, True, "end")
    text(50, 105, title, 41, INK, True)
    text(52, 143, "Ask for the destination ID or the next key when the two differ. A strict pass needs both correct"
         " answers and stops on all five views.", 18, MUTED)
    text(52, 174, "Retained means the same group passed at this check and the previous one, 3,072 updates earlier.", 18, MUTED)
    styles = [(FIT, "7 5", f"Practice originals   /   {PRACTICE:,}"),
              (NOW, "", f"Fresh strict   /   {FRESH:,}"), (KEPT, "", f"Fresh retained   /   {FRESH:,}")]
    for i, (color, dash, name) in enumerate(styles):
        x = (52, 512, 970)[i]
        path(f"M{x} 219h50", color, 3, dash)
        mark(x+25, 219, i)
        text(x+65, 225, name, 18, color, True)

    for col, (seed, rows) in enumerate(curves.items()):
        left = 52+456*col
        x0, y0, w, h = left+50, 310, 344, 223
        text(left, 276, f"Seed {seed}", 23, INK, True)
        label = f"{rows[-1].kept:,} retained"
        text(left+410, 276, label, 19, KEPT, True, "end")
        for value in (0, 25, 50, 75, 100):
            y = round(y0+h*(1-value/100))
            path(f"M{x0} {y}h{w}", RULE)
            text(x0-10, y+5, f"{value}%", 14, MUTED, False, "end")
        for step in (FIRST, EARLY, 36864, 49152):
            if step <= end:
                x = round(x0+w*(step-FIRST)/(end-FIRST))
                path(f"M{x} {y0+h}v5")
                text(x, y0+h+27, f"{step:,}", 15, MUTED, False, "middle")
        for i, ((color, dash, _), key, total) in enumerate(zip(
                styles, ("practice", "strict", "kept"), (PRACTICE, FRESH, FRESH), strict=True)):
            points = [(round(x0+w*j/(len(rows)-1), 2), round(y0+h*(1-getattr(r, key)/total), 2))
                      for j, r in enumerate(rows)]
            path("M"+" L".join(f"{x} {y}" for x, y in points), color, 3 if i == 2 else 2.3, dash)
            for x, y in points:
                mark(x, y, i)
    text(720, 599, "Total optimizer updates   ·   one measurement per marker", 16, MUTED, False, "middle")
    path("M52 625H1388")
    text(52, 671, "What persisted across four checkpoints?", 28, INK, True)
    text(52, 706, f"Early requires a pass at both {EARLY-INTERVAL:,} and {EARLY:,}. Late requires both {end-INTERVAL:,}"
         f" and {end:,}. The overlap counts groups that passed all four.", 17, MUTED)
    positions = (286, 431, 592, 720, 846, 984, 1139, 1309)
    text(72, 754, "Seed", 16, MUTED, True)
    names = ("Panel", "Early", "All four", "Lost", "Gained", "Late", "Net", "Late ≥ 90%")
    for x, name in zip(positions, names, strict=True):
        text(x, 754, name, 16, MUTED, True, "end")
    for i, seed in enumerate(SEEDS):
        y = 787+72*i
        if i % 2 == 0:
            rect(52, y-23, 1336, 66, "#f0f5f6")
        text(72, y+14, seed, 19, INK, True)
        for j, (panel, label) in enumerate((("fresh", "Fresh"), ("validation", "Replay"))):
            item = pairs[str(seed)]["counts"][panel]
            both, lost, new = (item[k] for k in ("retained", "lost", "gained"))
            gate = 10*(both+new) >= 9*CONFLICTS[panel]
            values = (label, f"{both+lost:,}", f"{both:,}", f"{lost:,}", f"{new:,}",
                      f"{both+new:,}", f"{new-lost:+,}", "Yes" if gate else "No")
            colors = (INK, INK, INK, LOST, KEPT, INK, INK, KEPT if gate else MUTED)
            for index, (x, label, color) in enumerate(zip(positions, values, colors, strict=True)):
                text(x, y+28*j, label, 17, color, index in (5, 6), "end")
    text(52, 1008, f"{passes} of 3 readers retained at least 90% on both panels at {end:,}."
         f" Fresh has {FRESH:,} groups and replay has {REPLAY:,}.", 18, INK, True)
    rect(0, 1040, 1440, 240, INK)
    text(52, 1084, "Who connects the two lookups?", 26, "#ffffff", True)
    text(52, 1119, "B then A was withheld from practice. The loop passes the first predicted key to a second call."
         " Direct asks for both steps at once.", 17, "#d9e7f2")
    for i, (seed, rows) in enumerate(curves.items()):
        x = 52+456*i
        text(x, 1168, seed, 17, "#b3c9d6", True)
        text(x+77, 1168, f"Loop {rows[-1].loop} / {PATHS}", 18, "#83ead3", True)
        text(x+253, 1168, f"Direct {rows[-1].native} / {PATHS}", 18, "#ffffff", True)
    text(52, 1217, "All six views of a group must pass. Loop requires both calls to be correct. Direct scores the final stopped answer.", 16, "#d9e7f2")
    text(52, 1249, "These readers practiced the components separately. Repeated checks on the same groups are development evidence.",
         16, "#d9e7f2")
    return "\n".join([*svg, "</g>", "</svg>"])+"\n"


def render(end):
    require(end in HORIZONS, "Unregistered field comparison")
    return draw(load(end), json.loads((ROOT/f"p4-pairs-{end}.json").read_bytes()), end)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=HORIZONS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = render(args.end)
    if args.check:
        require((ROOT/f"p4-fields-{args.end}.svg").read_text() == result, "Field chart differs")
    else:
        print(result, end="")
