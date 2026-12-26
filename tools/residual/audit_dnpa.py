"""Check published pilot totals and reproduce the packet learning curves."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean, median

from sss.suites.ascii_school.dnpa_report import SEEDS, ARMS, STEPS

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v1"


def audit(root):
    summary = json.loads((root / "summary.json").read_text())
    groups = defaultdict(list)
    for line in (root / "curves.jsonl").read_text().splitlines():
        record = json.loads(line)
        t, h = record["training"], record["heldout"]
        if (t["step"] != record["step"] or h["correct"] != sum(h["by_hop"])
                or not 0 <= h["all_correct"] <= h["both"] <= h["correct"] // 2 <= 192):
            raise ValueError("Inconsistent held-out scores")
        for key, edit in h["edits"].items():
            if key != "original" and not (
                0 <= edit["both"] <= min(h["edits"]["original"]["correct"], edit["correct"]) <= 192
                and 0 <= edit["flips"] <= 192
            ):
                raise ValueError("Bad pair totals")
        if record["step"] and any(h["credit"][c]["zero"]["ratio"] != 1.
                                  for c in ("single", "shared", "triple")):
            raise ValueError("Zero reference changed")
        groups[record["seed"], record["arm"]].append(record)
    if set(groups) != {(s, a) for s in SEEDS for a in ARMS}:
        raise ValueError("Missing or extra run")
    for name in ARMS:
        runs = summary["arms"][name]
        if [r["seed"] for r in runs] != list(SEEDS):
            raise ValueError("Unpaired seeds")
        for out in runs:
            rows = groups[out["seed"], name]
            if [r["step"] for r in rows] != STEPS:
                raise ValueError("Missing checkpoint")
            end = rows[-1]["heldout"]
            if (out["groups"] != end["all_correct"] or out["heldout"] != end["correct"]
                    or out["fit"] != rows[-1]["training"]["fit"]["correct"]):
                raise ValueError("Endpoint mismatch")
            for label, code in (("groups", "all_correct"), ("answers", "correct")):
                a, b, c = (rows[i]["heldout"][code] for i in (0, 4, 8))
                size = 192 if label == "groups" else 384
                if not max(0, b + c - size - a) <= out["retained_" + label] <= min(size - a, b, c):
                    raise ValueError("Infeasible retention")
            seconds = rows[-1]["training"]["wall_s"] + sum(r["heldout"]["probe_s"] for r in rows)
            if out["groups_per_s"] != out["retained_groups"] / seconds:
                raise ValueError("Wrong elapsed rate")
    for s in SEEDS:
        if len({groups[s, a][0]["heldout"]["student"] for a in ARMS}) != 1:
            raise ValueError("Unmatched student")
    return groups


def chart(groups):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 460" role="img">',
           '<title>Oracle copy learning and causal robustness by training step</title>',
           '<rect width="960" height="460" fill="#fafaf8"/>',
           '<g font-family="system-ui,sans-serif" fill="#172935" font-size="15">']
    def text(x, y, label, size=15, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{label}</text>')
    text(35, 37, "The decoder learned to copy faster with a frozen value encoder", 24)
    text(35, 65, "Three-seed means  ·  32 tables per update  ·  320 supervised tokens per update")
    styles = [("fixed-zero", "#00796d", "Frozen producer"), ("fixed-bp", "#214d91", "Exact credit"),
              ("fixed-dni", "#a64c16", "Unconditioned"), ("fixed-conditioned", "#803c87", "Gated")]
    for i, (name, color, label) in enumerate(styles):
        x = 40 + i * 224
        svg.append(f'<path d="M{x} 98 h30" stroke="{color}" stroke-width="4"/>')
        text(x + 39, 103, label)
    for x, label, field, limit in ((68, "Held-out answers", "correct", 384),
                                    (543, "All eight variants correct", "all_correct", 192)):
        text(x, 147, label, 18)
        for j in range(5):
            y = 365 - 48 * j
            svg.append(f'<path d="M{x} {y} h372" stroke="#cdd6da"/>')
            text(x - 10, y + 5, limit * j // 4, 13, "end")
            text(x + j * 93, 389, 48 * j, 13, "middle")
        for name, color, _ in styles:
            points = []
            for i, step in enumerate(STEPS):
                value = mean(groups[s, name][i]["heldout"][field] for s in SEEDS)
                points.append(f"{x + step * 372 / 192:.1f},{365 - value * 192 / limit:.1f}")
            dash = ' stroke-dasharray="6 6"' if name == "fixed-conditioned" else ""
            svg.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"{dash}/>')
    text(480, 416, "Optimizer updates", 14, "middle")
    text(35, 445, "Oracle routes only. Both synthetic arms overlap near zero. Each group contains one table and seven edits.", 14)
    return "\n".join(svg + ["</g></svg>"]) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=ROOT)
    p.add_argument("--write-chart", action="store_true")
    args = p.parse_args()
    groups = audit(args.root)
    picture = args.root / "learning.svg"
    if args.write_chart:
        picture.write_text(chart(groups))
    elif picture.read_text() != chart(groups):
        raise ValueError("Plot changed")
    for n in (1, 4, 8):
        data = [groups[s, "fixed-bp"][n]["heldout"] for s in SEEDS]
        for case in ("single", "shared", "triple"):
            print(STEPS[n], case, [round(median(h["credit"][case][a]["ratio"] for h in data), 6)
                                   for a in ("mean", "linear", "dni", "gated", "shifted")])
    print("Verified", len(groups), "runs and", sum(map(len, groups.values())), "observations")


if __name__ == "__main__":
    main()
