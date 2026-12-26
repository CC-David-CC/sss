"""Aggregate paired reader roles, interventions and provisional credit diagnostics."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.records import digest
from .dnpa_comparison import paired
from .dnpa_memory_report import alignment, turnover
from . import dnpa_exposure, dnpa_quota, dnpa_share
from .dnpa_share import MODES, SEEDS, STEPS, order


def window(events):
    out = dict(updates=len(events), nll=mean(x["nll"] for x in events),
               opened=sum(x["open"] for x in events))
    for name in ("ste", "reader", "shift") + (("mean",) if "mean" in events[0] else ()):
        rows = [e[name] for e in events]
        out[name] = dict(alignment([r[:4] for r in rows]), signs=sum(r[4] for r in rows))
    return out


def run(root, seed, arm, ids, pilot, schedule=order):
    path = root / f"{seed}-{arm}"
    train = json.loads((path / "curve.json").read_bytes())
    replay = json.loads((path / "replay.json").read_bytes())
    spec = train["spec"]
    if ((spec["seed"], spec["arm"]) != (seed, arm) or spec["pilot"] != digest(pilot)
            or spec["order"] != digest(schedule(seed)) or spec["panels"] != pilot["panels"]
            or spec["panels"] | {"heldout": replay["heldout"]} != ids
            or [e["step"] for e in train["events"]] != list(range(1, 97))):
        raise ValueError("Wrong practice or probe")
    last = 0
    elapsed = 0
    rows, masks = [], {}
    for t, dev, obs in zip(STEPS, train["rows"], replay["probes"], strict=True):
        mask = obs.pop("mask")
        if (dev["step"] != t or len(mask) != 192 or sum(mask) != obs["groups"]
                or any(type(x) is not int or x not in (0, 1) for x in mask)
                or set(obs["modes"]) != MODES.keys()):
            raise ValueError("Invalid observation")
        masks[t] = mask
        if t:
            obs["change"] = turnover(masks[last], mask)
        elapsed += obs["probe_s"]
        rows.append(dict(seed=seed, arm=arm, training=dev, heldout=obs,
                         practice=window(train["events"][last:t]) if t else None))
        last = t
    a, b, c = [masks[t] for t in (0, pilot["middle"], 96)]
    kept = [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]
    result = dict(spec=spec, training_s=train["seconds"], probe_s=elapsed, peak=train["peak"],
                  checkpoint=train["checksum"], kept=sum(kept), lost=turnover(b, c)["lost"],
                  per_s=sum(kept)/(train["seconds"]+elapsed))
    return rows, result, kept


def contrasts(exposure, quota=False):
    if quota:
        pairs = [("oracle", "shuffle")]
        for credit in ("exact", "ste", "reader"):
            pairs.extend(("early_"+credit, s+"_"+credit) for s in ("free", "late", "alternating"))
            for s in dnpa_quota.SCHEDULES:
                controls = ["always", "oracle", "shuffle", "static"]
                if credit == "reader":
                    controls.extend(s+"_"+c for c in ("shift", "mean", "exact"))
                pairs.extend((s+"_"+credit, c) for c in controls)
        return pairs
    if not exposure:
        return [(a, b) for a in ("ste", "exact", "reader") for b in
                ("always", "never", "oracle", "shuffle", "shift", "exact", "ste") if a != b]
    pairs = [("open_"+arm, arm) for arm in dnpa_exposure.LEARNED]
    for prefix in ("", "open_"):
        for arm in ("ste", "exact", "reader"):
            controls = ["always", "never", "oracle", "shuffle"]
            controls.extend(prefix+a for a in dnpa_exposure.LEARNED if arm != a)
            pairs.extend((prefix+arm, control) for control in controls)
    return pairs


def main():
    p = argparse.ArgumentParser()
    p.add_argument("study", type=Path)
    p.add_argument("out", type=Path)
    version = p.add_mutually_exclusive_group()
    version.add_argument("--exposure", action="store_true")
    version.add_argument("--quota", action="store_true")
    args = p.parse_args()
    protocol = dnpa_quota if args.quota else dnpa_exposure if args.exposure else dnpa_share
    arms = protocol.ARMS
    _, ids = protocol.generate(("practice", "validation", "heldout"))
    pilot = json.loads((args.study / "pilot.json").read_bytes())
    if (protocol.select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}):
        raise ValueError("Wrong calibration")
    schedule = dnpa_quota.order if args.quota else order
    runs = {(s, a): run(args.study, s, a, ids, pilot, schedule) for s in SEEDS for a in arms}
    for s in SEEDS:
        if len({runs[s, a][0][0]["training"]["model"] for a in arms}) != 1:
            raise ValueError("Different starting weights")
        for left, right in zip(runs[s, "always"][0], runs[s, "zero"][0], strict=True):
            if left["training"] != right["training"] or left["practice"] != right["practice"]:
                raise ValueError("Zero gate update changed the control")
    results = {a: [runs[s, a][1] for s in SEEDS] for a in arms}
    effects = {}
    for a, b in contrasts(args.exposure, args.quota):
        effects[a+"-"+b] = paired([
            [x-y for x, y in zip(runs[s, a][2], runs[s, b][2], strict=True)]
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
