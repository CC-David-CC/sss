"""Verify regenerated graph identities, timing, matched observations and turnover."""

import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.dnpa_binding import SEEDS, STEPS, binding_data, schedule
from sss.suites.ascii_school.dnpa_memory import ARMS, CUTS, DEPTHS, select

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v8"


def check_change(old, new, change):
    x, y, z = [change[k] for k in ("retained", "lost", "gained")]
    if min(x, y, z) < 0 or x+y != old or x+z != new or x+y+z > 192:
        raise ValueError("Impossible turnover")


def check_score(h):
    if ("mask" in h or "answer_mask" in h or not 0 <= h["groups"] <= h["correct"] <= 192
            or not 0 <= h["gate"] <= 192 or not 0 <= h["ready"] <= 192
            or len(h["edits"]) != 10 or abs(h["nll"]-sum(h["nll_fields"])/2) > 1e-5):
        raise ValueError("Invalid depth observation")
    for name, edit in h["edits"].items():
        relevant = name in ("key", "relation", "needed", "query_flip", "tag_flip")
        bound = edit["flips"] if relevant else 192-edit["flips"]
        if (not h["groups"] <= edit["both"] <= min(h["correct"], edit["correct"], bound)
                or not 0 <= edit["flips"] <= 192 or not 0 <= edit["correct"] <= 192
                or (relevant and not 0 <= edit["directional"] <= 192)):
            raise ValueError("Invalid causal result")


def check_run(run, rows, middle):
    times = 0
    last = None
    for row, step in zip(rows, STEPS, strict=True):
        if row["training"]["step"] != step or set(row["heldout"]) != set(map(str, DEPTHS)):
            raise ValueError("Wrong observations")
        for depth, h in row["heldout"].items():
            check_score(h)
            times += h["probe_s"]
            for key in ("correct", "groups"):
                if last:
                    check_change(last["heldout"][depth][key], h[key], h[key+"_change"])
                if depth == "128":
                    check_change(row["heldout"]["64"][key], h[key], h[key+"_from64"])
        if last:
            work = row["practice"]
            n = step - last["training"]["step"]
            if (work["updates"] != n or work["reference_calls"] != 64*n
                    or work["calls"] != (128 if row["arm"] == "exact" else 64)*n
                    or len(work["boundary"]) != len(CUTS)
                    or min(work[k] for k in ("production", "shadow", "predictor")) < 0):
                raise ValueError("Wrong recurrent work")
            for v in work["boundary"] + [work["gradient"]]:
                if (v["reference_sq"] <= 0 or min(v["relative_l2"], v["scale"]) < 0
                        or (v["cosine"] is not None and abs(v["cosine"]) > 1.00001)
                        or (row["arm"] == "exact" and v["relative_l2"] > 1e-5)):
                    raise ValueError("Invalid gradient diagnostic")
        last = row
    if abs(run["probe_s"]-times) > 1e-9 or run["training_s"] <= 0:
        raise ValueError("Invalid elapsed time")
    for key in ("correct", "groups"):
        base, mid, end = [rows[STEPS.index(t)]["heldout"]["64"][key] for t in (0, middle, 48)]
        stats = run[key]
        kept, lost = stats["kept"], stats["lost"]
        if (not max(0, mid-end) <= lost <= min(mid, 192-end)
                or not max(0, mid-lost-base) <= kept <= min(mid-lost, 192-base)
                or stats["per_s"] != kept/(run["training_s"]+run["probe_s"])):
            raise ValueError("Impossible retention or rate")


def audit(root=ROOT):
    summary = json.loads((root / "summary.json").read_text())
    pilot = summary["calibration"]
    _, ids = binding_data(("practice", "validation", "heldout"), recurrent=True)
    if (summary["panels"] != ids or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}
            or select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["order"] != digest(schedule(6199, "balanced"))
            or (pilot["restart"]["split"], pilot["restart"]["step"]) != (8, 16)):
        raise ValueError("Bad pilot or panel drift")
    parents = {r["seed"]: r["training"]["student"] for r in map(json.loads,
               (root.parent / "dnpa-v3/curves.jsonl").read_text().splitlines())
               if r["arm"] == "router" and r["step"] == 384}
    results = summary["results"]
    if set(results) != set(ARMS) or any(len(v) != len(SEEDS) for v in results.values()):
        raise ValueError("Incomplete experiments")
    rows = list(map(json.loads, (root / "curves.jsonl").read_text().splitlines()))
    expected = [(s, a, t) for s in SEEDS for a in ARMS for t in STEPS]
    if [(r["seed"], r["arm"], r["training"]["step"]) for r in rows] != expected:
        raise ValueError("Changed trajectory order")
    groups = {(s, a): [r for r in rows if (r["seed"], r["arm"]) == (s, a)] for s in SEEDS for a in ARMS}
    for i, seed in enumerate(SEEDS):
        if len({digest(groups[seed, a][0]["training"]) for a in ARMS}) != 1:
            raise ValueError("Unmatched initial state")
        for a in ARMS:
            r = results[a][i]
            spec = r["spec"]
            if ((spec["seed"], spec["arm"]) != (seed, a) or spec["parent"] != parents[seed]
                    or spec["order"] != digest(schedule(seed, "balanced"))
                    or spec["pilot"] != digest(pilot) or spec["panels"] != pilot["panels"]):
                raise ValueError("Wrong parent, pilot or schedule")
            check_run(r, groups[seed, a], pilot["middle"])
    for label, e in summary["effects"].items():
        a, b = label.split("-")
        counts = [x["groups"]["kept"]-y["groups"]["kept"] for x, y in zip(results[a], results[b])]
        if counts != e["counts"] or abs(sum(counts)/576-e["effect"]) > 1e-12:
            raise ValueError("Wrong paired effect")
    return groups, summary


if __name__ == "__main__":
    groups, summary = audit()
    for arm in ARMS:
        print(arm, [r["groups"]["kept"] for r in summary["results"][arm]])
