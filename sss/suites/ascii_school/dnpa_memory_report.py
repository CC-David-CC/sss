"""Join only fully replayed recurrent trajectories and publish aggregate counts."""

import argparse
import json
from math import sqrt
from pathlib import Path
from statistics import mean

from sss.records import digest
from .dnpa_binding import SEEDS, STEPS, binding_data, schedule
from .dnpa_comparison import paired
from .dnpa_memory import ARMS, CUTS, DEPTHS, select


def alignment(rows):
    dot, p, r, error = map(sum, zip(*rows, strict=True))
    if min(p, error) < 0 or r <= 0 or abs(p+r-2*dot-error) > (p+r)*1e-5:
        raise ValueError("Inconsistent squared error")
    return dict(cosine=dot/sqrt(p*r) if p else None, relative_l2=sqrt(error/r),
                scale=sqrt(p/r), reference_sq=r)


def window(events):
    return dict(updates=len(events), gradient=alignment([e["gradient"] for e in events]),
                boundary=[alignment([e["boundary"][i] for e in events]) for i in range(len(CUTS))],
                ready=mean(e["ready"] for e in events), late=mean(e["late"] for e in events),
                fields=[mean(e["fields"][j] for e in events) for j in range(2)],
                **{k: sum(e[k] for e in events) for k in
                   ("production", "predictor", "shadow", "calls", "reference_calls")})


def turnover(a, b):
    return dict(retained=sum(x and y for x, y in zip(a, b, strict=True)),
                gained=sum(not x and y for x, y in zip(a, b, strict=True)),
                lost=sum(x and not y for x, y in zip(a, b, strict=True)))


def collect(root, seed, arm, ids, pilot):
    path = root / f"{seed}-{arm}"
    run = json.loads((path / "curve.json").read_bytes())
    replay = json.loads((path / "replay.json").read_bytes())
    spec = run["spec"]
    if ((spec["seed"], spec["arm"]) != (seed, arm) or spec["pilot"] != digest(pilot)
            or spec["order"] != digest(schedule(seed, "balanced"))
            or spec["panels"] | {"heldout": replay["heldout"]} != ids):
        raise ValueError("Wrong practice or probe")
    events = run["events"]
    if len(events) != 48:
        raise ValueError("Incomplete schedule")
    for i, e in enumerate(events, 1):
        if (e["step"] != i or len(e["boundary"]) != len(CUTS) or e["reference_calls"] != 64
                or e["calls"] != (128 if arm == "exact" else 64)
                or (arm in ("semantic", "shuffle")) != (e["winner"] is not None)):
            raise ValueError("Wrong execution")
    elapsed = 0
    rows, outcomes = [], {}
    last = 0
    for t, train, panels in zip(STEPS, run["rows"], replay["probes"], strict=True):
        if train["step"] != t or set(panels) != set(map(str, DEPTHS)):
            raise ValueError("Missing checkpoint or depth")
        row = dict(seed=seed, arm=arm, training=train, heldout=panels,
                   practice=window(events[last:t]) if t else None)
        for depth in DEPTHS:
            obs = panels[str(depth)]
            elapsed += obs["probe_s"]
            for name, key in (("groups", "mask"), ("correct", "answer_mask")):
                mask = obs.pop(key)
                if (len(mask) != 192 or any(type(x) is not int or x not in (0, 1) for x in mask)
                        or sum(mask) != obs[name]):
                    raise ValueError("Incorrect count")
                obs[name+"_change"] = turnover(outcomes[last, depth, name], mask) if t else None
                if depth > 64:
                    obs[name+"_from64"] = turnover(outcomes[t, 64, name], mask)
                outcomes[t, depth, name] = mask
            if any(x > y for x, y in zip(outcomes[t, depth, "groups"], outcomes[t, depth, "correct"])):
                raise ValueError("Incomplete group")
        rows.append(row)
        last = t
    result = dict(spec=spec, training_s=run["seconds"], probe_s=elapsed, peak=run["peak"],
                  teacher_correct=sum(e["winner"] for e in events) if arm in ("semantic", "shuffle") else None)
    masks = {}
    for name in ("correct", "groups"):
        a, b, c = [outcomes[t, 64, name] for t in (0, pilot["middle"], 48)]
        kept = [int(not x and y and z) for x, y, z in zip(a, b, c, strict=True)]
        result[name] = dict(kept=sum(kept), lost=turnover(b, c)["lost"],
                            per_s=sum(kept)/(run["seconds"]+elapsed))
        masks[name] = kept
    return rows, result, masks["groups"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("study", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    _, ids = binding_data(("practice", "validation", "heldout"), recurrent=True)
    pilot = json.loads((args.study / "pilot.json").read_bytes())
    if (select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}):
        raise ValueError("Wrong calibration")
    runs = {(s, a): collect(args.study, s, a, ids, pilot) for s in SEEDS for a in ARMS}
    for s in SEEDS:
        if len({digest(runs[s, a][0][0]["training"]) for a in ARMS}) != 1:
            raise ValueError("Different starting state")
    results = {a: [runs[s, a][1] for s in SEEDS] for a in ARMS}
    effects = {}
    for a, controls in (("semantic", ("exact", "chunk", "mean", "shuffle", "context")),
                        ("context", ("exact", "chunk", "mean", "shifted", "dni")),
                        ("dni", ("mean", "chunk")), ("exact", ("chunk", "suffix"))):
        for b in controls:
            effects[a+"-"+b] = paired([[x-y for x, y in zip(runs[s, a][2], runs[s, b][2], strict=True)]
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
