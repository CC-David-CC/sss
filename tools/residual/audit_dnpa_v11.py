"""Check paired roles, dependency-specific contrasts and practice credit bounds."""

import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school import dnpa_quota, dnpa_share
from sss.suites.ascii_school.dnpa_share import ARMS, MODES, SEEDS, STEPS, order
from sss.suites.ascii_school.dnpa_share_report import contrasts
from .audit_dnpa_v8 import check_change

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v11"


def score(h, arm):
    modes = h["modes"]
    if ("mask" in h or modes.keys() != MODES.keys() or not 0 <= h["groups"] <= min(modes.values())
            or max(modes.values()) > 192 or sum(modes.values()) > h["both"]
            or not 0 <= h["both"] <= min(h["readers"]) or max(h["readers"]) > 768
            or sum(h["readers"])-h["both"] > 768 or not 0 <= h["forced"] <= 768
            or not 0 <= h["routes"] <= 768 or not all(0 <= n <= 768 for n in h["opened"])):
        raise ValueError("Invalid groups")
    if arm in ("always", "zero", "never"):
        expected = 0 if arm == "never" else 768
        if h["opened"] != [expected, expected]:
            raise ValueError("Broken static control")
    names = {"low0", "low1", "key", "relation", "needed", "alternative", "irrelevant", "ids", "order"}
    if set(h["edits"]) != names:
        raise ValueError("Missing intervention")
    for name, e in h["edits"].items():
        for j in (0, 1):
            both, flips = e["both"][j], e["flips"][j]
            if not (sum(modes.values()) <= both <= h["readers"][j] and 0 <= flips <= 768):
                raise ValueError("Incorrect contrast")
            if name.startswith("low"):
                if any(e["gate"]):
                    raise ValueError("Gate saw a request bit")
                if j == int(name[-1]):
                    continue
                for condition in ("relevant", "nuisance"):
                    p = e[condition]
                    bound = p["flips"] if condition == "relevant" else 384-p["flips"]
                    if p["count"] != 384 or not 0 <= p["both"] <= bound <= 384:
                        raise ValueError("Invalid sibling result")
                if any(e["relevant"][k]+e["nuisance"][k] != e[k][j] for k in ("both", "flips")):
                    raise ValueError("Unmatched sibling totals")
                if arm == "never" and (e["relevant"]["flips"] or e["relevant"]["state"]):
                    raise ValueError("Sibling visible when closed")
            elif both > (flips if name in ("key", "relation", "needed") else 768-flips):
                raise ValueError("Impossible edit")


def audit(root=ROOT, *, protocol=dnpa_share):
    arms = protocol.ARMS
    exposure = protocol is not dnpa_share
    quota = protocol is dnpa_quota
    schedule = dnpa_quota.order if quota else order
    summary = json.loads((root / "summary.json").read_bytes())
    pilot = summary["calibration"]
    _, ids = protocol.generate(("practice", "validation", "heldout"))
    if (summary["panels"] != ids or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}
            or protocol.select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["order"] != digest(schedule(6199))
            or (pilot["restart"]["split"], pilot["restart"]["step"]) != (8, 16)):
        raise ValueError("Bad pilot or panel drift")
    parents = {r["seed"]: r["training"]["student"] for r in map(json.loads,
               (root.parent / "dnpa-v3/curves.jsonl").read_text().splitlines())
               if r["arm"] == "router" and r["step"] == 384}
    results = summary["results"]
    rows = list(map(json.loads, (root / "curves.jsonl").read_text().splitlines()))
    expected = [(s, a, t) for s in SEEDS for a in arms for t in STEPS]
    if (set(results) != set(arms) or any(len(v) != len(SEEDS) for v in results.values())
            or [(r["seed"], r["arm"], r["training"]["step"]) for r in rows] != expected):
        raise ValueError("Wrong trajectory order")
    groups = {(s, a): [r for r in rows if (r["seed"], r["arm"]) == (s, a)] for s in SEEDS for a in arms}
    for i, seed in enumerate(SEEDS):
        if len({groups[seed, a][0]["training"]["model"] for a in arms}) != 1:
            raise ValueError("Different initial weights")
        for arm in arms:
            stats = results[arm][i]
            spec = stats["spec"]
            if ((spec["seed"], spec["arm"]) != (seed, arm) or spec["order"] != digest(schedule(seed))
                    or spec["parent"] != parents[seed] or spec["pilot"] != digest(pilot)
                    or spec["panels"] != pilot["panels"]):
                raise ValueError("Different practice or model")
            trajectory = groups[seed, arm]
            elapsed = 0
            old = None
            for t, r in zip(STEPS, trajectory, strict=True):
                h = r["heldout"]
                score(h, arm)
                elapsed += h["probe_s"]
                if old:
                    work = r["practice"]
                    count = 32*(t-old["training"]["step"])
                    if work["updates"]*32 != count or not 0 <= work["opened"] <= count:
                        raise ValueError("Wrong practice budget")
                    for k in ("ste", "reader", "shift") + (("mean",) if exposure else ()):
                        g = work[k]
                        if (not 0 <= g["signs"] <= count or g["relative_l2"] < 0 or g["reference_sq"] <= 0
                                or g["cosine"] is not None and abs(g["cosine"]) > 1.00001):
                            raise ValueError("Invalid diagnostic")
                    check_change(old["heldout"]["groups"], h["groups"], h["change"])
                old = r
            a, b, c = [trajectory[STEPS.index(t)]["heldout"]["groups"] for t in (0, pilot["middle"], 96)]
            lost, kept = stats["lost"], stats["kept"]
            if (not max(0, b-c) <= lost <= min(b, 192-c)
                    or not max(0, b-lost-a) <= kept <= min(b-lost, 192-a)
                    or elapsed != stats["probe_s"] or stats["training_s"] <= 0
                    or stats["per_s"] != kept/(elapsed+stats["training_s"])):
                raise ValueError("Wrong retention or rate")
        for zero, always in zip(groups[seed, "zero"], groups[seed, "always"], strict=True):
            if any(zero[k] != always[k] for k in ("training", "practice")):
                raise ValueError("Zero gate credit changed weights")
    expected = {a+"-"+b for a, b in contrasts(exposure, quota)}
    if set(summary["effects"]) != expected:
        raise ValueError("Missing comparison")
    for key, effect in summary["effects"].items():
        a, b = key.split("-")
        counts = [x["kept"]-y["kept"] for x, y in zip(results[a], results[b], strict=True)]
        if effect["counts"] != counts or abs(effect["effect"]-sum(counts)/576) > 1e-12:
            raise ValueError("Wrong paired effect")
    return groups, summary


if __name__ == "__main__":
    groups, summary = audit()
    for a in ARMS:
        print(a, [x["kept"] for x in summary["results"][a]])
