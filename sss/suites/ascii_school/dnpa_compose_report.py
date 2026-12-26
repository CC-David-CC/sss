"""Reduce paired membership trajectories without exporting example identities."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.records import digest
from .dnpa_comparison import paired
from .dnpa_compose import ARMS, SEEDS, STEPS, generate, order, requests, select
from .dnpa_memory_report import alignment, turnover


def check_masks(obs, transfer, pair=requests):
    groups, both = (obs.pop(k) for k in ("mask", "both_mask"))
    for mask, name in ((both, "both"), (groups, "groups")):
        if (len(mask) != 192 or any(type(x) is not int or x not in (0, 1) for x in mask)
                or sum(mask) != obs[name]):
            raise ValueError("Invalid mask")
    by = [[0, 0, 0] for _ in range(4)]
    for i, (g, b) in enumerate(zip(groups, both, strict=True)):
        a, c = pair(i, transfer)
        counts = by[3-(a ^ c).bit_count()]
        if g > b:
            raise ValueError("Group missing original")
        counts[0] += 1
        counts[1] += g
        counts[2] += b
    if obs["overlap"] != [x[:2] for x in by]:
        raise ValueError("Wrong overlap")
    obs["overlap"] = by
    return groups, both


def collect(root, seed, arm, ids, pilot, *, pair=requests, diagnostic=None):
    if diagnostic is None:
        diagnostic = arm in ("ste", "soft", "warm", "expected")
    path = root / f"{seed}-{arm}"
    run = json.loads((path / "curve.json").read_bytes())
    replay = json.loads((path / "replay.json").read_bytes())
    spec = run["spec"]
    if ((spec["seed"], spec["arm"]) != (seed, arm) or spec["pilot"] != digest(pilot)
            or spec["order"] != digest(order(seed)) or spec["panels"] != pilot["panels"]
            or spec["panels"] | {"heldout": replay["heldout"]} != ids or len(run["events"]) != 48):
        raise ValueError("Wrong practice or probe")
    rows, masks, kept = [], {}, {}
    last = 0
    elapsed = 0
    for t, train, panels in zip(STEPS, run["rows"], replay["probes"], strict=True):
        if train["step"] != t or set(panels) != {"base", "transfer"}:
            raise ValueError("Missing observation")
        window = run["events"][last:t]
        practice = None
        if t:
            moments = [e["moments"] for e in window]
            practice = dict(updates=t-last, nll=mean(e["nll"] for e in window),
                            objective=mean(e["objective"] for e in window),
                            ste=alignment(moments) if diagnostic else None)
        for key, obs in panels.items():
            elapsed += obs["probe_s"]
            for name, mask in zip(("groups", "both"), check_masks(obs, key == "transfer", pair), strict=True):
                if t:
                    obs[name+"_change"] = turnover(masks[last, key, name], mask)
                masks[t, key, name] = mask
        rows.append(dict(seed=seed, arm=arm, training=train, heldout=panels, practice=practice))
        last = t
    result = dict(spec=spec, training_s=run["seconds"], probe_s=elapsed, peak=run["peak"],
                  checkpoint=run["checksum"])
    for key in ("base", "transfer"):
        result[key] = {}
        for name in ("groups", "both"):
            a, b, c = [masks[t, key, name] for t in (0, pilot["middle"], 48)]
            gains = [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]
            result[key][name] = dict(kept=sum(gains), lost=turnover(b, c)["lost"],
                                     per_s=sum(gains)/(run["seconds"]+elapsed))
            if name == "groups":
                kept[key] = gains
    return rows, result, kept


def main():
    p = argparse.ArgumentParser()
    p.add_argument("study", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    _, ids = generate(("practice", "validation", "heldout"))
    pilot = json.loads((args.study / "pilot.json").read_bytes())
    if (select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}):
        raise ValueError("Wrong calibration")
    runs = {(s, a): collect(args.study, s, a, ids, pilot) for s in SEEDS for a in ARMS}
    for s in SEEDS:
        if len({runs[s, a][0][0]["training"]["model"] for a in ARMS}) != 1:
            raise ValueError("Different starting weights")
    results = {a: [runs[s, a][1] for s in SEEDS] for a in ARMS}
    effects = {}
    for key in ("base", "transfer"):
        effects[key] = {}
        for a in ARMS:
            if a == "ste":
                continue
            effects[key][a+"-ste"] = paired([
                [x-y for x, y in zip(runs[s, a][2][key], runs[s, "ste"][2][key], strict=True)]
                for s in SEEDS])
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(calibration=pilot, panels=ids, results=results, effects=effects),
                  out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for rows, _, _ in runs.values():
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
