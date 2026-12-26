"""Check equality endpoints and re-read earlier control evidence without pooling tasks."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.suites.ascii_school.equality_controls import controls, identity, panel
from .audit_t3_lookup import audit as first
from .audit_t3_middle import audit as middle

BASE = Path(__file__).resolve().parents[2] / "docs" / "residual"
ROOT = BASE / "t3-equal-v1"


def endpoints():
    _, older = first()
    probes = older["heldout"] + [item["probe"] for item in middle()["middle"]]
    return {(p["seed"], p["k"]): p for p in probes}


def count(n, high):
    if type(n) is not int or not 0 <= n <= high:
        raise ValueError("Count outside panel")


def check_scores(s):
    if (s["families"], s["total"]) != (12, 48):
        raise ValueError("Wrong panel size")
    count(s["complete"], 12)
    count(s["constant"], 12-s["complete"])
    count(s["exact"], 48)
    count(s["most_common"], 48)
    count(s["distinct"], 48)
    if (not s["complete"]*4 <= s["exact"] <= 36+s["complete"]-s["constant"]
            or s["distinct"]*s["most_common"] < 48
            or s["distinct"]+s["most_common"] > 49):
        raise ValueError("Inconsistent family totals")
    for key, n in (("relevant", 48), ("nuisance", 24)):
        e = s[key]
        count(e["flips"], n)
        count(e["both"], e["flips"] if key == "relevant" else n-e["flips"])
        if (e["pairs"] != n or e["both"] < s["complete"]*(n//12)
                or 48*e["both"] > n*s["exact"]
                or e["flips"] > n-s["constant"]*(n//12)):
            raise ValueError("Inconsistent paired outcomes")


def validate(rows):
    prior = endpoints()
    version = identity(panel("development"))
    if [(r["seed"], r["k"]) for r in rows] != sorted(prior):
        raise ValueError("Missing, duplicate or reordered checkpoint")
    for r in rows:
        p = prior[r["seed"], r["k"]]
        if ((r["checkpoint"], r["candidate"], r["panel"]) !=
                (p["checkpoint"], p["candidate"], version) or len(r["passes"]) != 3):
            raise ValueError("Wrong checkpoint, panel or depth")
        for stage in r["passes"]:
            check_scores(stage["first"])
            count(stage["ties"], 48)
            count(stage["yes"], 48-stage["ties"])
            count(stage["preferred"], 48-stage["ties"])
            count(stage["preferred_groups"], stage["preferred"]//4)
            if not isfinite(stage["signed_margin"]) or any(
                    not 0 <= stage[k] <= 2.00001 for k in ("relevant_distance", "nuisance_distance")):
                raise ValueError("Invalid readout")
        score = r["generated"]
        check_scores(score)
        count(r["yes"], 48)
        count(r["no"], 48-r["yes"])
        if not score["exact"] <= r["yes"]+r["no"] or score["exact"] > r["passes"][-1]["first"]["exact"]:
            raise ValueError("Invalid generation totals")


def summarize(rows):
    validate(rows)
    result = {}
    for k in (1, 2, 3):
        runs = [r for r in rows if r["k"] == k]
        result[str(k)] = {name: [r["generated"][name] for r in runs]
                          for name in ("exact", "complete", "distinct", "constant")}
    return dict(protocol="t3-equal-v1", split="development", round=16, seeds=[5211, 5212, 5213],
                panel=identity(panel("development")), controls=controls(), by_k=result)


def audit(root=ROOT):
    rows = list(map(json.loads, (root/"curves.jsonl").read_bytes().splitlines()))
    if summarize(rows) != json.loads((root/"summary.json").read_bytes()):
        raise ValueError("Changed summary or controls")
    return rows


def contrasts():
    """Report two separate historical diagnostics from their original audited aggregates."""
    from .audit_dnpa_v12 import audit as sharing
    groups, _ = sharing()
    packet = {}
    for arm in ("oracle", "always", "never", "shuffle", "shift", "open_ste", "open_exact", "open_reader"):
        values = [v[-1]["heldout"] for (_, name), v in groups.items() if name == arm]
        if len(values) != 3:
            raise ValueError("Incomplete control seeds")
        packet[arm] = dict(groups=sum(h["groups"] for h in values))
        for kind in ("relevant", "nuisance"):
            edges = [h["edits"][name][kind] for h in values for name in ("low0", "low1")]
            packet[arm][kind] = {k: sum(e[k] for e in edges) for k in ("count", "both", "flips")}
    lookup = {}
    prior = endpoints()
    for k in (1, 2, 3):
        plain = [p["results"]["plain"]["passes"] for p in prior.values() if p["k"] == k]
        lookup[k] = [{name: {key: sum(v[t]["edits"][name][key] for v in plain)
                             for key in ("flips", "both")} for name in ("key", "needed", "order", "ids", "irrelevant")}
                     for t in range(3)]
    return dict(v12_step96=packet, t3_round16_plain=lookup)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare-controls", action="store_true")
    args = parser.parse_args()
    runs = audit()
    print(json.dumps(summarize(runs)["by_k"]))
    if args.compare_controls:
        print(json.dumps(contrasts()))
