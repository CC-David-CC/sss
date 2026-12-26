"""Regenerate the route panels and check public aggregates without Torch."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_route_report import ARMS, PANELS, SEEDS, STEPS, order
from sss.suites.ascii_school.dnpa_routes import routing_panels

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v3"


def check_counts(h, name, packet):
    active = [384, 256, 128] if name == "heldout" else [384, 384, 384, 384, 192]
    sizes = [a - b for a, b in zip(active, active[1:] + [0], strict=True)]
    edits = h["edits"]
    if (h["count"] != 384 or sum(h["by_hop"]) != h["correct"]
            or any(not 0 <= x <= n for x, n in zip(h["by_hop"], sizes, strict=True))
            or edits["original"]["correct"] + edits["relation"]["correct"] != h["correct"]
            or edits["relation"]["both"] != h["both"] or len(edits) != 8
            or "groups_mask" in h or "answers_mask" in h):
        raise ValueError("Panel mismatch")
    for key, pair in edits.items():
        if key == "original":
            continue
        if (not 0 <= h["all_correct"] <= pair["both"] <= min(pair["correct"], edits["original"]["correct"])
                or not 0 <= pair["flips"] <= 192):
            raise ValueError("Pair mismatch")
        if key in ("key", "relation", "needed"):
            if pair["both"] > pair["flips"]:
                raise ValueError("Missing contrast")
        elif pair["both"] + pair["flips"] > 192:
            raise ValueError("Invalid invariance")
    if packet:
        c = h["checks"]
        if (c["active"] != active or c["correct_with_route"] + c["correct_without_route"] != h["correct"]
                or not c["correct_with_route"] <= h["routes"] <= 384 - c["correct_without_route"]
                or c["free"] != [p["route"] for p in h["passes"]]
                or any(not 0 <= x <= n for key in ("free", "teacher_prefix")
                       for x, n in zip(c[key], active, strict=True))):
            raise ValueError("Route mismatch")


def audit(root=ROOT):
    ids = panel_ids(routing_panels())
    parents = {x["seed"]: x["training"]["student"] for x in map(json.loads,
               (root.parent / "dnpa-v2/curves.jsonl").read_text().splitlines())
               if x["arm"] == "zero" and x["step"] == 384}
    summary = json.loads((root / "summary.json").read_text())
    runs = summary["results"]
    data = {}
    for row in map(json.loads, (root / "curves.jsonl").read_text().splitlines()):
        key = row["seed"], row["arm"], row["step"]
        if key in data or row["training"]["step"] != row["step"]:
            raise ValueError("Duplicate or mismatched checkpoint")
        data[key] = row
    if set(data) != {(s, a, t) for s in SEEDS for a in ARMS for t in STEPS} or set(runs) != set(ARMS):
        raise ValueError("Incomplete block")
    for arm in ARMS:
        for seed, run in zip(SEEDS, runs[arm], strict=True):
            rows = [data[seed, arm, t] for t in STEPS]
            spec = run["spec"]
            if (spec["seed"] != seed or spec["arm"] != arm or spec["panels"] != ids
                    or spec["order"] != order(seed)
                    or (arm != "token" and (spec["parent"] != parents[seed]
                        or rows[0]["training"]["student"] != parents[seed]))):
                raise ValueError("Unmatched experiment")
            probes = sum(x[k]["probe_s"] for x in rows for k in PANELS)
            if probes != run["probes_s"]:
                raise ValueError("Timing mismatch")
            for k in PANELS:
                for x in rows:
                    check_counts(x[k], k, arm != "token")
                end = rows[-1][k]
                if run[k]["routes"] != end.get("routes"):
                    raise ValueError("Route count mismatch")
                for unit, field, size in (("answers", "correct", 384), ("groups", "all_correct", 192)):
                    a, b, c = (rows[i][k][field] for i in (0, 3, 5))
                    count = run[k]["kept_" + unit]
                    if (run[k]["correct" if size == 384 else "groups"] != c
                            or not max(0, b + c - a - size) <= count <= min(size - a, b, c)
                            or run[k][unit + "_per_s"] != count / (run["wall_s"] + probes)):
                        raise ValueError("Retention mismatch")
    for label, effects in summary["effects"].items():
        a, b = label.split("-")
        for k in PANELS:
            counts = [x[k]["kept_groups"] - y[k]["kept_groups"]
                      for x, y in zip(runs[a], runs[b], strict=True)]
            if counts != effects[k]["counts"] or abs(mean(counts) / 192 - effects[k]["effect"]) > 1e-12:
                raise ValueError("Paired difference mismatch")
    return data


def plot(data):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 410" role="img">',
             '<title>Effect of practice route supervision on complete groups</title>',
             '<rect width="940" height="410" fill="#fbfaf6"/>',
             '<g font-family="system-ui,sans-serif" fill="#17364b" font-size="14">']
    def label(x, y, name, size=14, align="start"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}">{name}</text>')
    label(28, 37, "When does route supervision help?", 25)
    label(28, 64, "All eight answers correct per graph   /   mean of three seeds   /   supervision ends at step 192")
    arms = [("router", "Router only", "#018070"), ("joint", "Joint", "#2e478e"),
            ("router_ce0", "Router only, no hints", "#a34519"), ("joint_ce0", "Joint, no hints", "#993e83")]
    for i, (_, name, color) in enumerate(arms):
        x = 34 + i * 220
        lines.append(f'<path d="M{x} 95 h26" stroke="{color}" stroke-width="3"/>')
        label(x + 34, 100, name)
    for l, k, name in [(66, "heldout", "One to three hops"), (526, "long", "Four to five hops")]:
        label(l, 140, name, 18)
        for j in range(5):
            y = 350 - 48 * j
            lines.append(f'<path d="M{l} {y} h360" stroke="#cad3d6"/>')
            label(l - 10, y + 5, 48*j, 13, "end")
        for t in STEPS:
            label(l + t*360/384, 373, t, 13, "middle")
        for arm, _, color in arms:
            points = []
            for t in STEPS:
                n = mean(data[s, arm, t][k]["all_correct"] for s in SEEDS)
                points.append(f"{l + t*360/384},{350-n:.2f}")
            dash = ' stroke-dasharray="6 5"' if arm == "joint" else ""
            lines.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"{dash}/>')
    label(470, 398, "Optimizer updates", 14, "middle")
    return "\n".join(lines + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--draw", action="store_true")
    args = parser.parse_args()
    data = audit()
    path = ROOT / "learning.svg"
    if args.draw:
        path.write_text(plot(data))
    if path.read_text() != plot(data):
        raise ValueError("Unexpected plot")
    print("Verified four panels and", len(data), "checkpoint observations")
