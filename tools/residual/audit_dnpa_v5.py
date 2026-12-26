"""Regenerate field panels, check matched budgets and print demand trajectories."""

import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.dnpa_fields import ARMS, SEEDS, STEPS, fields, plan
from sss.suites.ascii_school.dnpa_field_report import DEMANDS, allocation

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v5"


def audit(root=ROOT):
    _, ids = fields()
    parents = {r["seed"]: r["training"]["student"] for r in map(json.loads,
               (root.parent / "dnpa-v3/curves.jsonl").read_text().splitlines())
               if r["arm"] == "router" and r["step"] == 384}
    report = json.loads((root / "summary.json").read_text())
    results = report["results"]
    index = {}
    for x in map(json.loads, (root / "curves.jsonl").read_text().splitlines()):
        key = x["seed"], x["arm"], x["training"]["step"]
        if key in index:
            raise ValueError("Duplicate checkpoint")
        index[key] = x
    if set(index) != {(s, a, t) for s in SEEDS for a in ARMS for t in STEPS}:
        raise ValueError("Incomplete comparison")
    for i, s in enumerate(SEEDS):
        order = plan(s)
        if (len({index[s, a, 0]["training"]["model"] for a in ARMS}) != 1
                or sorted(j for e in order for j in e["indices"]) != list(range(1536))):
            raise ValueError("Unmatched start or order")
        for a in ARMS:
            r = results[a][i]
            spec = r["spec"]
            if (spec["panels"] != ids or spec["order"] != digest(order) or spec["seed"] != s
                    or spec["arm"] != a or spec["parent"] != parents[s]):
                raise ValueError("Changed inputs")
            for w, start in zip(r["windows"], (0, 24), strict=True):
                budget = 0 if a == "ready" else 384
                if w["applied"] != budget or not 0 <= w["field_one"] <= budget:
                    raise ValueError("Wrong budget")
                if a not in ("ready", "adaptive") and w["field_one"] != sum(
                        allocation(a, e, [0., 0.])[1].count(1) for e in order[start:start+24]):
                    raise ValueError("Unmatched coverage")
            if r["probes"] != sum(index[s, a, t]["probe_s"] for t in STEPS):
                raise ValueError("Timing mismatch")
            for d in DEMANDS:
                for t in STEPS:
                    h = index[s, a, t][d]
                    if (not 0 <= h["groups"] <= h["correct"] <= 192 or len(h["edits"]) != 7
                            or not 0 <= h["brier"] <= 1 or not 0 <= h["confidence"] <= 1):
                        raise ValueError("Invalid counts")
                    for k, e in h["edits"].items():
                        flip = e["flips"] if k in ("key", "relation", "needed") else 192-e["flips"]
                        if not h["groups"] <= e["both"] <= min(h["correct"], e["correct"], flip):
                            raise ValueError("Invalid pair")
                for unit, field in (("hit", "correct"), ("group", "groups")):
                    x, y, z = (index[s, a, t][d][field] for t in (0, 24, 48))
                    count = r[d][unit]
                    if (not max(0, y+z-x-192) <= count <= min(192-x, y, z)
                            or r[d][unit+"_per_s"] != count / (r["seconds"] + r["probes"])):
                        raise ValueError("Retention or rate mismatch")
    for key, effects in report["effects"].items():
        a, b = key.split("-")
        for d in DEMANDS:
            counts = [x[d]["group"] - y[d]["group"] for x, y in zip(results[a], results[b], strict=True)]
            if counts != effects[d]["counts"] or abs(sum(counts)/576-effects[d]["effect"]) > 1e-10:
                raise ValueError("Effect mismatch")
    return index, results


if __name__ == "__main__":
    index, results = audit()
    for arm in ARMS:
        for demand in DEMANDS:
            print(arm, demand, [sum(index[s, arm, t][demand]["groups"] for s in SEEDS) for t in STEPS],
                  sum(r[demand]["group"] for r in results[arm]))
