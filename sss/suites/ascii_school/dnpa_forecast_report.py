"""Replay every use forecast from previously settled practice, then aggregate."""

import argparse
import json
from pathlib import Path
from statistics import mean

from .dnpa_binding import BUDGETS, SEEDS, binding_data, schedule
from .dnpa_binding_report import collect
from .dnpa_comparison import paired
from .dnpa_forecast import ARMS, lag


def confirm(entry, e, arm):
    fields = [(i//6 % 2) ^ q for i, q in zip(entry["order"], entry["query"], strict=True)][:16]
    if fields != e["fields"] or sorted(entry["permutation"]) != list(range(16)):
        raise ValueError("Changed practice requests")
    if not all(len(e[k]) == 16 for k in ("use", "prediction", "correction", "actual")):
        raise ValueError("Missing packet record")
    if any(x not in (0, 1) for x in e["use"]) or any(x < 0 for k in ("actual", "correction") for x in e[k]):
        raise ValueError("Invalid outcome")


def history(events, seed, budget, arm):
    counts = [[1,1] for _ in range(4)]
    pending = []
    for v, (entry, e) in enumerate(zip(schedule(seed, budget), events, strict=True)):
        confirm(entry, e, arm)
        if v >= lag(arm):
            for k, winner in pending[v-lag(arm)]:
                counts[k][winner] += 1
        if e["settled"] != max(0, v-lag(arm)+1):
            raise ValueError("Feedback from wrong version")
        states = [2*q + i//6 % 2 for i,q in zip(entry["order"],entry["query"],strict=True)][:16]
        p = [counts[k][1]/sum(counts[k]) for k in states]
        if arm == "rule":
            p = e["fields"]
        if arm == "shuffle":
            p = [p[j] for j in entry["permutation"]]
        if arm == "uniform":
            p = [.5]*16
        if any(abs(a-b)>1e-6 for a,b in zip(p,e["prediction"],strict=True)):
            raise ValueError("Forecast cannot be recovered from settled practice")
        decision = "forecast"
        if arm in ("wait", "abstain") and any(max(x,1-x) < .9 for x in p):
            decision = "wait" if arm == "wait" else "zero"
        if arm in ("exact", "query"):
            decision = "wait"
        if arm == "ready":
            decision = "zero"
        if e["decision"] != decision or (e["lead"] is None) != (decision == "wait"):
            raise ValueError("Unmatched decision")
        if decision != "forecast" and e["actual"] != e["correction"]:
            raise ValueError("Nonzero provisional credit")
        pending.append(list(zip(states, e["use"], strict=True)))


def window(events):
    entries = [(p, f, w) for e in events for p,f,w in
               zip(e["prediction"],e["fields"],e["use"],strict=True)]
    return dict(steps=len(events), wait=sum(e["decision"]=="wait" for e in events),
                zero=sum(e["decision"]=="zero" for e in events),
                forecast=sum(e["decision"]=="forecast" for e in events),
                brier=mean((p-f)**2 for p,f,_ in entries),
                winner_correct=sum(w==f for _,f,w in entries),
                ties=sum(p==.5 for p,_,_ in entries),
                resolved_correct=sum(p!=.5 and (p>.5)==f for p,f,_ in entries),
                correction=mean(x for e in events for x in e["correction"]),
                actual=mean(x for e in events for x in e["actual"]))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    _, ids = binding_data(("practice", "validation", "heldout"), forecast=True)
    calibration = json.loads((args.root / "pilot.json").read_text())
    runs = {}
    for s in SEEDS:
        for b in BUDGETS:
            for a in ARMS:
                result, rows, kept = collect(args.root, ids, calibration, s, b, a, validate=confirm)
                trace = json.loads((args.root / f"{s}-{b}-{a}/events.json").read_text())
                history(trace, s, b, a)
                result["feedback"] = window(trace)
                start = 0
                for row in rows[1:]:
                    end = row["training"]["step"]
                    row["feedback"] = window(trace[start:end])
                    start = end
                runs[s,b,a] = result, rows, kept
        if len({(runs[s,b,a][0]["spec"]["parent"], runs[s,b,a][1][0]["training"]["model"])
                for b in BUDGETS for a in ARMS}) != 1:
            raise ValueError("Different starting states")
    results, effects = {}, {}
    for b in BUDGETS:
        results[b] = {a:[runs[s,b,a][0] for s in SEEDS] for a in ARMS}
        effects[b] = {}
        for a,c in (("learned","exact"), ("learned","rule"), ("learned","shuffle"),
                    ("lag8","learned"), ("wait","lag8"), ("wait","abstain"), ("wait","exact")):
            effects[b][a+"-"+c] = paired([[x-y for x,y in zip(runs[s,b,a][2],runs[s,b,c][2],strict=True)]
                                         for s in SEEDS])
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(calibration=calibration, panels=ids, results=results, effects=effects),
                  out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for _, rows, _ in runs.values():
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
