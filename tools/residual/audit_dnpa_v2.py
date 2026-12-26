"""Regenerate v2 panels, check public counts and draw matched learning curves."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.dnpa_comparison import ARMS, SEEDS, STEPS
from sss.suites.ascii_school.dnpa_generalization import independent_panels, panel_ids

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v2"


def order(seed, epochs):
    rng = Random(f"dnpa-schedule-v1/{seed}")
    steps = []
    for _ in range(epochs):
        indices = rng.sample(range(1536), 1536)
        steps.extend(indices[i:i + 32] for i in range(0, 1536, 32))
    return digest(steps)


def audit(root):
    manifest = panel_ids(independent_panels())
    summary = json.loads((root / "summary.json").read_text())
    calibration = summary["calibration"]
    if (calibration["panels"] != manifest or calibration["order"] != order(6199, 2)
            or [(r["rate"], r["groups"], r["exact_restart"]) for r in calibration["candidates"]]
            != [(.1, 133, True), (.3, 173, True)] or calibration["rate"] != .3):
        raise ValueError("Calibration mismatch")
    expected = {(seed, arm) for seed in SEEDS for arm in ARMS}
    orders = {s: order(s, 8) for s in SEEDS}
    for spec in summary["contracts"]:
        key = spec["seed"], spec["arm"]
        if (key not in expected or spec["panels"] != manifest or spec["order"] != orders[key[0]]
                or spec["steps"] != 384 or spec["dropout"] != (.3 if key[1] == "dropout" else 0.)):
            raise ValueError("Unexpected or unpaired run")
        expected.remove(key)
    if expected:
        raise ValueError("Missing run")
    receipts = {}
    for line in (root / "curves.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = row["seed"], row["arm"], row["step"]
        h, t = row["heldout"], row["training"]
        if (key in receipts or t["step"] != key[2] or h["step"] != key[2]
                or h["count"] != 384 or sum(h["by_hop"]) != h["correct"]
                or not 0 <= h["all_correct"] <= h["both"] <= h["correct"] // 2 <= 192
                or t["early_steps"] != (t["step"] if row["arm"] == "early" else 0)):
            raise ValueError("Observation mismatch")
        receipts[key] = row
    if set(receipts) != {(s, a, i) for s in SEEDS for a in ARMS for i in STEPS}:
        raise ValueError("Missing observations")
    for j, s in enumerate(SEEDS):
        drift = json.loads((root / f"drift-{s}.json").read_text())
        if len({receipts[s, a, 0]["training"]["student"] for a in ARMS}) != 1:
            raise ValueError("Different initialization")
        for i in STEPS:
            for k in ("student", "predictor"):
                if receipts[s, "context", i]["training"][k] != receipts[s, "early", i]["training"][k]:
                    raise ValueError("Early update changed model")
        for a in ARMS:
            result = summary["arms"][a]["runs"][j]
            rows = [receipts[s, a, i] for i in STEPS]
            final = rows[-1]
            elapsed = final["training"]["wall_s"] + sum(x["heldout"]["probe_s"] for x in rows)
            if (result["seed"] != s or result["measured_s"] != elapsed
                    or result["heldout"] != final["heldout"]["correct"]
                    or result["groups"] != final["heldout"]["all_correct"]
                    or result["fit"] != final["training"]["fit"]["correct"]):
                raise ValueError("Endpoint mismatch")
            for label, field, count in (("answers", "correct", 384), ("groups", "all_correct", 192)):
                init, mid, end = [rows[i]["heldout"][field] for i in (0, -2, -1)]
                retained = result["kept_" + label]
                if (not max(0, mid + end - count - init) <= retained <= min(count - init, mid, end)
                        or result[label + "_per_s"] != retained / elapsed):
                    raise ValueError("Inconsistent retention")
            if [x["step"] for x in drift[a]] != list(STEPS[1:]):
                raise ValueError("Incomplete drift series")
        if (drift["context"] != drift["early"]
                or any(x["parameters"]["distance"] != 0. for x in drift["bp"])
                or any(x["displacement"]["norm"] != 0. for x in drift["zero"])):
            raise ValueError("Control drift")
    return receipts


def plot(data):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 472" role="img">',
             '<title>Paired learning and diversity of value encodings</title>',
             '<rect width="980" height="472" fill="#f9faf7"/>',
             '<g font-family="system-ui,sans-serif" fill="#153143" font-size="14">']
    def label(x, y, string, size=14, align="start"):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}">{string}</text>')
    label(36, 42, "Can the decoder still distinguish the values?", 26)
    label(36, 69, "Oracle routing  ·  means across three seeds  ·  320 supervised tokens per update", 16)
    palette = [("zero", "#007766", "Frozen"), ("bp", "#214f9c", "Exact"),
               ("dropout", "#724ea5", "Dropout"), ("scale", "#9a6313", "Scaled exact"),
               ("context", "#b82e4a", "Context DNI"), ("dni", "#404751", "Plain DNI")]
    for i, (_, color, name) in enumerate(palette):
        x = 36 + i * 154
        lines.append(f'<path d="M{x} 106 h26" stroke="{color}" stroke-width="3"/>')
        label(x + 34, 111, name)
    for left, maximum, title in [(66, 192, "Complete edit groups"), (551, 24, "Effective rank of 256 value encodings")]:
        label(left, 157, title, 17)
        for j in range(5):
            y = 376 - j * 48
            lines.append(f'<path d="M{left} {y} h372" stroke="#ccd7da"/>')
            label(left - 9, y + 5, maximum * j // 4, 13, "end")
        for step in (0, 48, 96, 192, 384):
            label(left + 372 * step / 384, 401, step, 13, "middle")
        for arm, color, _ in palette:
            points = []
            for step in STEPS:
                rows = [data[s, arm, step]["heldout"] for s in SEEDS]
                v = mean(h["all_correct"] if maximum == 192 else h["geometry"]["rank"] for h in rows)
                points.append(f"{left + 372 * step / 384:.1f},{376 - 192 * v / maximum:.2f}")
            dash = ' stroke-dasharray="6 5"' if arm in ("dni", "scale") else ""
            lines.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"{dash}/>')
    label(490, 426, "Optimizer updates", 14, "middle")
    label(36, 454, "Both DNI curves overlap at zero groups. Rank measures the spread of information across feature directions.")
    return "\n".join(lines + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--draw", action="store_true")
    args = p.parse_args()
    data = audit(ROOT)
    chart = ROOT / "learning.svg"
    if args.draw:
        chart.write_text(plot(data))
    if chart.read_text() != plot(data):
        raise ValueError("Plot mismatch")
    print("Verified four panels, calibration and", len(data), "checkpoint observations")
