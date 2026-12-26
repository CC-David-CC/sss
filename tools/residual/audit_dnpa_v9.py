"""Regenerate both membership panels and audit the three-seed aggregate release."""

import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.dnpa_compose import ARMS, SEEDS, STEPS, generate, order, select
from .audit_dnpa_v8 import check_change

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v9"


def check_score(h, arm, key):
    counts = [48]*4 if key == "base" else [0, 96, 96, 0]
    if ("mask" in h or "both_mask" in h or not 0 <= h["groups"] <= h["both"] <= min(h["readers"])
            or not max(h["readers"]) <= 192 or len(h["readers"]) != 2
            or sum(h["readers"])-h["both"] > 192 or not 0 <= h["membership"] <= 576
            or any(not 0 <= h[k] <= 192 for k in ("routes", "forced", "shuffled"))
            or (arm == "exclusive" and h["membership"])
            or (arm == "oracle" and (h["routes"] != 192 or h["both"] != h["forced"]))
            or [r[0] for r in h["overlap"]] != counts
            or any(not 0 <= g <= b <= n for n, g, b in h["overlap"])
            or [sum(r[i] for r in h["overlap"]) for i in (1, 2)] != [h["groups"], h["both"]]):
        raise ValueError("Invalid membership result")
    if set(h["edits"]) != {"key", "relation", "needed", "alternative", "irrelevant", "order",
                           "ids", "tag", "joint", "request"}:
        raise ValueError("Missing causal intervention")
    for name, e in h["edits"].items():
        for j in (0, 1):
            relevant = name in ("key", "relation", "needed", "tag") or (name == "request" and j == 0)
            flips = e["flips"][j]
            if (not 0 <= flips <= 192 or not 0 <= e["route_flips"][j] <= 192
                    or not h["groups"] <= e["both"][j] <= min(h["readers"][j], flips if relevant else 192-flips)
                    or (relevant and not 0 <= e["directional"][j] <= 192)):
                raise ValueError("Inconsistent intervention")


def check_run(run, rows, middle, diagnostics=("ste", "soft", "warm", "expected")):
    elapsed = 0
    old = None
    for t, row in zip(STEPS, rows, strict=True):
        if row["training"]["step"] != t or set(row["heldout"]) != {"base", "transfer"}:
            raise ValueError("Missing observation")
        for key, h in row["heldout"].items():
            check_score(h, row["arm"], key)
            elapsed += h["probe_s"]
            if old:
                for name in ("both", "groups"):
                    check_change(old["heldout"][key][name], h[name], h[name+"_change"])
        if old:
            work = row["practice"]
            diag = work["ste"]
            if (work["updates"] != t-old["training"]["step"]
                    or (diag is not None) != (row["arm"] in diagnostics)
                    or diag and (diag["relative_l2"] < 0 or diag["reference_sq"] <= 0
                                 or diag["cosine"] is not None and abs(diag["cosine"]) > 1.00001)):
                raise ValueError("Invalid gradient observation")
        old = row
    if run["probe_s"] != elapsed or run["training_s"] <= 0:
        raise ValueError("Wrong timing")
    for key in ("base", "transfer"):
        for name in ("both", "groups"):
            a, b, c = [rows[STEPS.index(t)]["heldout"][key][name] for t in (0, middle, 48)]
            stats = run[key][name]
            kept, lost = stats["kept"], stats["lost"]
            if (not max(0, b-c) <= lost <= min(b, 192-c)
                    or not max(0, b-lost-a) <= kept <= min(b-lost, 192-a)
                    or stats["per_s"] != kept/(run["training_s"]+elapsed)):
                raise ValueError("Impossible retention or rate")


def audit_membership(root, arms, generate, select, contrasts, diagnostics):
    summary = json.loads((root / "summary.json").read_text())
    pilot = summary["calibration"]
    _, ids = generate(("practice", "validation", "heldout"))
    if (summary["panels"] != ids or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}
            or select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["order"] != digest(order(6199))
            or (pilot["restart"]["split"], pilot["restart"]["step"]) != (8, 16)):
        raise ValueError("Bad pilot or panel drift")
    parents = {r["seed"]: r["training"]["student"] for r in map(json.loads,
               (root.parent / "dnpa-v3/curves.jsonl").read_text().splitlines())
               if r["arm"] == "router" and r["step"] == 384}
    results = summary["results"]
    if set(results) != set(arms) or any(len(v) != len(SEEDS) for v in results.values()):
        raise ValueError("Incomplete experiments")
    rows = list(map(json.loads, (root / "curves.jsonl").read_text().splitlines()))
    expected = [(s, a, t) for s in SEEDS for a in arms for t in STEPS]
    if [(r["seed"], r["arm"], r["training"]["step"]) for r in rows] != expected:
        raise ValueError("Changed trajectory order")
    groups = {(s, a): [r for r in rows if (r["seed"], r["arm"]) == (s, a)] for s in SEEDS for a in arms}
    for i, seed in enumerate(SEEDS):
        if len({groups[seed, a][0]["training"]["model"] for a in arms}) != 1:
            raise ValueError("Unmatched initial state")
        for a in arms:
            r = results[a][i]
            spec = r["spec"]
            if ((spec["seed"], spec["arm"]) != (seed, a) or spec["parent"] != parents[seed]
                    or spec["order"] != digest(order(seed))
                    or spec["pilot"] != digest(pilot) or spec["panels"] != pilot["panels"]):
                raise ValueError("Wrong parent, pilot or schedule")
            check_run(r, groups[seed, a], pilot["middle"], diagnostics)
    for key in ("base", "transfer"):
        effects = summary["effects"][key]
        if set(effects) != contrasts:
            raise ValueError("Missing contrast")
        for label, e in effects.items():
            a, b = label.split("-")
            counts = [x[key]["groups"]["kept"]-y[key]["groups"]["kept"]
                      for x, y in zip(results[a], results[b], strict=True)]
            if counts != e["counts"] or abs(sum(counts)/576-e["effect"]) > 1e-12:
                raise ValueError("Wrong paired effect")
    return groups, summary


def audit(root=ROOT):
    return audit_membership(root, ARMS, generate, select, {a+"-ste" for a in ARMS if a != "ste"},
                            {"ste", "soft", "warm", "expected"})


if __name__ == "__main__":
    groups, summary = audit()
    for arm in ARMS:
        print(arm, [r["base"]["groups"]["kept"] for r in summary["results"][arm]])
