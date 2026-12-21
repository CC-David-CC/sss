"""Publish only aggregate measurements from a complete CPU fixture."""

import argparse
import json
from pathlib import Path
from statistics import mean, median

from sss.suites.ascii_school.residual import ARMS
from sss.suites.ascii_school.residual_report import collect, require
from sss.suites.ascii_school.results_matrix import write

p = argparse.ArgumentParser()
p.add_argument("source", type=Path)
p.add_argument("cost", type=Path)
p.add_argument("out", type=Path)
args = p.parse_args()
doc = collect(args.source)
rows = []
pairs = {p["id"]: p for p in doc["pairs"]}
require(
    len(pairs) == 18
    and not doc["excluded"]
    and all(r["eligible"] for r in pairs.values()),
    "Need all paired CPU runs",
)
for r in doc["runs"]:
    c = r["config"]
    a = r["rounds"]
    last = a[-1]
    s = last["storage"]
    rows.append(
        {
            "arm": c["arm"],
            "seed": c["seed"],
            "parent_24": r["original"]["frozen"]["exact"],
            "conversion_24": r["conversion"]["frozen"]["exact"],
            "end_24": last["frozen"],
            "always_24": last["always"],
            "fresh_64": sum(t["fresh"] for t in a),
            "familiar_16": last["familiar"],
            "fresh_delta_pp": pairs[r["id"]]["fresh_delta_pp"],
            "mean_lost": mean(t["lost"] for t in a),
            "mean_error_norm": mean(t["lost_norm"] for t in a),
            "carry_bytes": s["carry_codes"] + s["carry_scales"],
            "checkpoint_bytes": last["checkpoint_bytes"],
            "training_tps": median(t["training_tps"] for t in a),
            "wall_s": sum(t["wall_s"] for t in a),
            "config": r["id"],
        }
    )
args.out.mkdir(parents=True, exist_ok=False)
write(args.out / "cpu.csv", rows)
timings = json.loads((args.cost / "timings.json").read_bytes())
require(
    len(timings) == 18
    and len({(t["seed"], t["arm"], t["pair"], t["observer"]) for t in timings}) == 18,
    "Wrong timing coverage",
)
write(args.out / "cpu-timing.csv", timings)
(args.out / "r4-plan.json").write_text(json.dumps(doc["manifest"], indent=2) + "\n")
for arm in ARMS:
    subset = [r for r in rows if r["arm"] == arm]
    print(
        arm,
        *[
            round(mean(row[k] for row in subset), 5)
            for k in (
                "parent_24",
                "conversion_24",
                "end_24",
                "always_24",
                "fresh_delta_pp",
                "mean_error_norm",
                "carry_bytes",
            )
        ],
    )
