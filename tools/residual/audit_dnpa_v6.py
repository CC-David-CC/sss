"""Audit validation calibration, panel hashes, eligible writes and public counts."""

import json
from pathlib import Path
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.dnpa_binding import ARMS, BUDGETS, SEEDS, STEPS, binding_data, schedule

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v6"


def audit(root=ROOT, *, forecast=False):
    if forecast:
        from sss.suites.ascii_school.dnpa_forecast import ARMS as arms
    else:
        arms = ARMS
    d = json.loads((root / "summary.json").read_text())
    data, ids = binding_data(("practice", "validation", "heldout"), forecast=forecast)
    pilot = d["calibration"]
    if ids != d["panels"] or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}:
        raise ValueError("Wrong panels")
    possible = []
    for t in (16, 24, 32):
        g = {a: next(x["validation"]["groups"] for x in rows if x["step"] == t)
             for a, rows in pilot["curves"].items()}
        if g["exact"] >= 48 and g["exact"] - max(g["uniform"], g["query"]) >= 20:
            possible.append(t)
    if pilot["passed"] != bool(possible) or pilot["middle"] != (possible[0] if possible else 24):
        raise ValueError("Incorrect validation rule")
    parents = {r["seed"]: r["training"]["student"] for r in map(json.loads,
               (root.parent / "dnpa-v3/curves.jsonl").read_text().splitlines())
               if r["arm"] == "router" and r["step"] == 384}
    rows = {}
    for x in map(json.loads, (root / "curves.jsonl").read_text().splitlines()):
        key = x["seed"], x["budget"], x["arm"], x["training"]["step"]
        if key in rows:
            raise ValueError("Duplicate checkpoint")
        h = x["heldout"]
        if (not 0 <= h["groups"] <= h["correct"] <= 192 or len(h["edits"]) != 10
                or not 0 <= h["brier"] <= 1 or not 0 <= h["gate"] <= 192
                or abs(h["nll"]-mean(h["nll_fields"])) > 1e-5):
            raise ValueError("Unmatched counts or fields")
        for name, edit in h["edits"].items():
            relevant = name in ("key", "relation", "needed", "query_flip", "tag_flip")
            limit = edit["flips"] if relevant else 192-edit["flips"]
            if not h["groups"] <= edit["both"] <= min(limit, h["correct"], edit["correct"]):
                raise ValueError("Invalid edit")
        rows[key] = x
    if set(rows) != {(s,b,a,t) for s in SEEDS for b in BUDGETS for a in arms for t in STEPS}:
        raise ValueError("Incomplete block")
    for i, s in enumerate(SEEDS):
        if len({rows[s,b,a,0]["training"]["model"] for b in BUDGETS for a in arms}) != 1:
            raise ValueError("Changed initialization")
        balanced = schedule(s, "balanced")
        for b in BUDGETS:
            order = schedule(s, b)
            if sorted(j for e in order for j in e["order"]) != list(range(1536)):
                raise ValueError("Wrong practice order")
            for t, e in enumerate(order):
                fields = [data["practice"]["original"][j]["oracle_tag"] ^ q
                          for j,q in zip(e["order"], e["query"], strict=True)][:16]
                if (sum(fields) != (8 if b == "balanced" else 4 if t < 24 else 12)
                        or e["order"] != balanced[t]["order"] or sum(e["query"][:16]) != 8
                        or sorted(e["permutation"]) != list(range(16))):
                    raise ValueError("Coverage mismatch")
            for a in arms:
                run = d["results"][b][a][i]
                spec = run["spec"]
                if (spec["pilot"] != digest(pilot) or spec["seed"] != s or spec["parent"] != parents[s]
                        or spec["arm"] != a or spec["budget"] != b or spec["order"] != digest(order)
                        or spec["panels"] != pilot["panels"]
                        or run["field_two"] != ([192,192] if b == "balanced" else [96,288])):
                    raise ValueError("Unmatched spec")
                if run["probes"] != sum(rows[s,b,a,t]["heldout"]["probe_s"] for t in STEPS):
                    raise ValueError("Unmatched times")
                for unit, field in (("answers", "correct"), ("groups", "groups")):
                    x, y, z = (rows[s,b,a,t]["heldout"][field] for t in (0, pilot["middle"], 48))
                    lost = run[unit+"_lost"]
                    if (not max(0, y-z) <= lost <= min(192-z, y)
                            or not max(0,y-lost-x) <= run[unit] <= min(192-x,y-lost)
                            or run[unit+"_per_s"] != run[unit]/(run["seconds"]+run["probes"])):
                        raise ValueError("Retention or timing mismatch")
    for b, effects in d["effects"].items():
        for label, e in effects.items():
            if forecast:
                a, c = label.split("-")
                other = b
            else:
                a, other, c = label.split("-")
            changes = [x["groups"]-y["groups"] for x,y in
                       zip(d["results"][b][a], d["results"][other][c], strict=True)]
            if e["counts"] != changes or abs(e["effect"]-sum(changes)/576)>1e-10:
                raise ValueError("Changed paired effect")
    return rows, d["results"]


if __name__ == "__main__":
    rows, results = audit()
    for b in BUDGETS:
        for a in ARMS:
            print(b, a, [sum(rows[s,b,a,t]["heldout"]["groups"] for s in SEEDS) for t in STEPS],
                  [r["groups"] for r in results[b][a]])
