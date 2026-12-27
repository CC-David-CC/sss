"""Read and validate the published E2 position diagnostic without controller weights."""

import argparse
from itertools import product
import json
from math import isfinite
from pathlib import Path
from xml.sax.saxutils import escape

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import publish, stable


PLAN = "78b48a87663778c66463785ad0122a47169c251c08edce8a7f39371d5c549786"
COHORT = "b79196dc89ddde232d53fc33eb0214d0e4137740372b14c52f460d9d3da17d75"
FOLDER = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition/E2-POSITION"
MODES = ("native", "first", "second", "both", "reverse", "equal")
LABELS = ("Learned attention", "Point at first only", "Point at second only",
          "Point at both in order", "Point in reverse", "Equal weights")
ORDERS = ("AA", "AB", "BA", "BB")
SEEDS = (7612, 7613, 7614)
STEPS = (9216, 12288)
GRID = tuple(product(SEEDS, STEPS))


def _action(row, order, native):
    need(row["n"] == row["eligible"] == 12 and row["hypothetical"] == 0,
         "Expected all first decisions to allow a second")
    need(row["ties"] == [[0]*4]*2, "Unexpected tied logits")
    counts = row["relations"]
    need(set(counts) <= set(ORDERS) and all(type(n) is int and n > 0 for n in counts.values())
         and sum(counts.values()) == 12, "Wrong number of keys")
    correct = counts.get(order, 0)
    need(row["both"] == row["both_relations"] == correct, "Incorrect joint decisions")
    need(all(type(row[k]) is int and 0 <= row[k] <= 12 for k in ("kept", "gained", "lost"))
         and row["kept"]+row["gained"] == correct and row["kept"]+row["lost"] == native
         and native + row["gained"] <= 12, "Unpaired key changes")
    need(all(len(row[k]) == 2 for k in ("fields", "slot_mass", "min_margin", "margin")), "Need both calls")
    for j in (0, 1):
        right = sum(n for name, n in counts.items() if name[j] == order[j])
        need(row["fields"][j] == [12, right, 12, 12], "Relation and non-relation fields disagree")
        need(0 <= row["slot_mass"][j] <= 1, "Invalid attention")
        minimum, mean = row["min_margin"][j], row["margin"][j]
        need(isfinite(mean) and isfinite(minimum) and minimum <= mean and minimum != 0
             and (right == 12) == (minimum > 0) and (right or mean < 0), "Invalid margins")


def verify(data, cohort):
    need(data["design"] == "E2-position-v1" and data["plan"] == PLAN and data["cohort"] == COHORT,
         "Changed plan or source")
    grid = {}
    for record in data["results"]:
        cell = seed, step = record["seed"], record["step"]
        need(cell in GRID and cell not in grid, "Unexpected controller")
        expected = cohort["runs"][f"{seed}-binary"]["models"][str(step)]["model"]
        need(expected == record["model"], "Different weights")
        modes = record["modes"]
        need(set(modes) == set(MODES), "Incomplete interventions")
        for name, setting in modes.items():
            rows = setting["orders"]
            need(set(rows) == set(ORDERS), "Incomplete instructions")
            for order, row in rows.items():
                _action(row, order, modes["native"]["orders"][order]["both"])
                if name == "native":
                    need(row["relations"] == {("AB" if order == "BA" else order): 12},
                         "Different native behavior")
                if name in ("both", "reverse", "equal"):
                    forced = {"both": 1, "reverse": 0, "equal": .5}[name]
                    need(row["slot_mass"] == [forced, forced], "Wrong intervention")
                if name in ("first", "second"):
                    j = int(name == "second")
                    need(row["slot_mass"][j] == 1, "Wrong single intervention")
                if name == "equal" and order == "BA":
                    need(rows["AB"]["relations"] == row["relations"], "Equal weights distinguish order")
            need(len(setting["edits"]) == 2, "Both instruction contrasts required")
            for j, edit in enumerate(setting["edits"]):
                # Each of the 24 pairs has two endpoints. Correct changes
                # yield two right, reversed changes zero, no change one.
                right = sum(row["fields"][j][1] for row in rows.values())
                need(edit["pairs"] == 24 and 0 <= edit["correct"] <= edit["changed"] <= 24
                     and right == 24-edit["changed"] + 2*edit["correct"], "Wrong edit comparison")
        grid[cell] = modes
    need(set(grid) == set(GRID), "All six readings required")
    return grid


def load(folder=FOLDER):
    stable(folder/"PLAN.md", PLAN)
    meta = json.loads(stable(folder.parent/"E2-POLICIES/scores.json", COHORT))
    return verify(json.loads((folder/"policy.json").read_bytes()), meta)


def chart(grid):
    """Report all pair choices and the weakest of the twelve second decisions."""
    ink, gray, green, gold = "#152f43", "#496171", "#006965", "#934105"
    art = ['<svg xmlns="http://www.w3.org/2000/svg" width="1096" height="940" viewBox="0 0 1096 940"',
           ' role="img" aria-labelledby="title description">',
           '<title id="title">Frozen controllers given the missing order, B then A</title>',
           '<desc id="description">The learned attention yields AB. With both attention positions set,',
           ' two controllers choose BA for all keys at both readings. The third goes from four to twelve.',
           ' These are conditional controller decisions without reader calls.</desc>',
           '<rect width="1096" height="940" fill="#ffffff"/>', '<g font-family="DejaVu Sans, sans-serif">']

    def box(x, y, width, height, fill, radius=0):
        art.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}"/>')

    def label(x, y, value, size=16, color=ink, weight=400, anchor="start"):
        art.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}"'
                   f' fill="{color}">{escape(str(value))}</text>')

    def ba(cell, mode):
        return grid[cell][mode]["orders"]["BA"]

    label(40, 36, "SSS    /    E2      •      FROZEN CONTROLLERS", 13, green, 700)
    label(40, 81, "Can the controller choose B, then A?", 36, ink, 700)
    label(40, 118, "Each cell counts correct decisions for all eight fields across both calls, out of 12 starting keys.", 18)
    label(40, 147, "The smaller text gives the operations chosen. Only the attention weights change within each column.", 16, gray)
    start, dx = 258, 133
    for j, seed in enumerate(SEEDS):
        label(start+dx*(2*j+1)-4, 197, f"Reader {seed}", 18, ink, 700, "middle")
    label(40, 228, "Controller updates", 14, gray, 700)
    for k, cell in enumerate(GRID):
        label(start+k*dx+62, 228, f"{cell[1]:,}", 15, gray, 700, "middle")
    for i, (mode, title) in enumerate(zip(MODES, LABELS)):
        y = 243+65*i
        label(40, y+35, title, 16, green if mode == "both" else ink, 700 if mode == "both" else 400)
        for k, cell in enumerate(GRID):
            row = ba(cell, mode)
            n = row["both"]
            pairs = row["relations"]
            desc = (next(iter(pairs)) if len(pairs) == 1 else
                    "  ".join(f"{key} ×{val}" for key, val in sorted(pairs.items())))
            fg, bg = ((green, "#d6eee9") if n == 12 else
                      ((gold, "#ffebcc") if n else (gray, "#eff3f6")))
            x = start+k*dx
            box(x, y, 125, 58, bg, 6)
            label(x+62, y+26, f"{n}/12", 19, fg, 700, "middle")
            label(x+62, y+47, desc, 13, fg, 400, "middle")
    label(40, 688, "How close was the second choice?", 24, ink, 700)
    label(40, 719, "Lowest score for A minus B over the 12 keys when pointed to both slots. Positive means every key chose A.", 16, gray)
    for k, cell in enumerate(GRID):
        v = ba(cell, "both")["min_margin"][1]
        label(start+k*dx+62, 768, f"{v:+.3f}", 20, green if v > 0 else gold, 700, "middle")
    label(40, 768, "Second-call margin", 16, ink, 700)
    box(40, 795, 1016, 1, "#cdd9dd")
    label(40, 833, "On the practiced orders AA, AB and BB, pointing at both preserved all 36 complete decisions in every column.")
    label(40, 864, "All second choices assume the first lookup returned a usable key. This figure measures the controller alone.")
    label(40, 899, "The same keys recur across checkpoints. Only three training histories are represented.", 15, gray)
    return ("\n".join(art+["</g>", "</svg>"])+"\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path, help="New SVG file")
    args = p.parse_args()
    print(publish(args.path, chart(load())))


if __name__ == "__main__":
    main()
