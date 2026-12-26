"""Aggregate demand-shift outcomes after checking prior-gain allocation."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.records import digest
from .dnpa_comparison import paired
from .dnpa_fields import ARMS, SEEDS, STEPS, fields, plan

DEMANDS = ("ready", "original", "reversed")


def allocation(arm, entry, gains):
    req = entry["request"]
    order = list(range(32))
    if arm == "adaptive":
        order.sort(key=lambda i: -gains[req[i]-1])
    rows = order[:16]
    fields = (entry["uniform"] if arm == "uniform" else
              [req[(i+16) % 32] if arm == "shifted" else req[i] for i in rows])
    return rows, fields


def collect(root, seed, arm, ids):
    path = root / f"{seed}-{arm}"
    data = json.loads((path / "replay.json").read_text())
    train = data["training"]
    spec = train["spec"]
    order = plan(seed)
    if (spec["panels"] != ids or spec["order"] != digest(order)
            or spec["seed"] != seed or spec["arm"] != arm):
        raise ValueError("Mismatched schedule")
    history = json.loads((path / "history.json").read_text())
    gains = [0., 0.]
    for v, (entry, e) in enumerate(zip(order, history, strict=True)):
        rows, selected = allocation(arm, entry, gains)
        if (e["version"] != v or e["rows"] != rows or e["chosen"] != selected
                or ((e["released"] is None) != (arm == "exact"))
                or (arm != "exact" and not 0 < e["released"] < e["feedback"])):
            raise ValueError("Using unavailable gains or invalid budget")
        gains = e["gains"]
    public = []
    masks = {}
    for t, obs, step in zip(train["rows"], data["observations"], STEPS, strict=True):
        if t["step"] != step or obs["step"] != step:
            raise ValueError("Changed checkpoint")
        row = dict(seed=seed, arm=arm, training=t, probe_s=obs["probe_s"])
        masks[step] = {}
        for demand in DEMANDS:
            h = obs[demand]
            masks[step][demand] = {}
            for k, count in (("hit", "correct"), ("group", "groups")):
                mask = h[k + "_mask"]
                if len(mask) != 192 or any(type(x) is not int or x not in (0, 1) for x in mask) or sum(mask) != h[count]:
                    raise ValueError("Mismatched mask")
                masks[step][demand][k] = mask
            if any(x > y for x, y in zip(h["group_mask"], h["hit_mask"], strict=True)):
                raise ValueError("Invalid group")
            row[demand] = {k: h[k] for k in ("correct", "groups", "confidence", "nll", "brier", "edits")}
        public.append(row)
    summary = dict(spec=spec, seconds=train["seconds"], peak=train["peak"], probes=sum(r["probe_s"] for r in public))
    summary["windows"] = []
    for start in (0, 24):
        events = history[start:start+24]
        summary["windows"].append(dict(
            field_one=sum(e["chosen"].count(1) for e in events) if arm != "ready" else 0,
            applied=384 if arm != "ready" else 0,
            feedback=mean(e["feedback"] for e in events), total=mean(e["total"] for e in events),
            release=None if arm == "exact" else mean(e["released"] for e in events),
            late_gain=mean(e["nll"]-e["after"] for e in events)))
    groups = {}
    for d in DEMANDS:
        summary[d] = {}
        for unit in ("hit", "group"):
            a, b, c = (masks[s][d][unit] for s in (0, 24, 48))
            kept = [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]
            if unit == "group":
                groups[d] = kept
            summary[d][unit] = sum(kept)
            summary[d][unit + "_per_s"] = sum(kept) / (summary["seconds"] + summary["probes"])
    return summary, public, groups


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    _, ids = fields()
    runs = {(s, a): collect(args.root, s, a, ids) for s in SEEDS for a in ARMS}
    for s in SEEDS:
        if len({(runs[s, a][0]["spec"]["parent"], runs[s, a][1][0]["training"]["model"]) for a in ARMS}) != 1:
            raise ValueError("Unmatched initial state")
    results = {a: [runs[s, a][0] for s in SEEDS] for a in ARMS}
    effects = {}
    for left, right in (("requested", "uniform"), ("requested", "shifted"), ("adaptive", "requested"),
                        ("exact", "ready"), ("uniform", "exact"), ("requested", "exact")):
        effects[left + "-" + right] = {
            d: paired([[x-y for x, y in zip(runs[s, left][2][d], runs[s, right][2][d], strict=True)]
                       for s in SEEDS]) for d in DEMANDS}
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(results=results, effects=effects), out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for _, rows, _ in runs.values():
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
