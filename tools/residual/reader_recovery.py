"""Reduce strict family transitions without releasing any per-example predictions."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_recovery import ARMS, READERS, STEPS, fresh
from sss.suites.ascii_school.structured_replication import fingerprint
from .audit_structured_replication import require
from .reader_binding import references
from .reader_exchange import EDITS, interval, score, turnover

PANELS = ("old", "fresh")
IMMEDIATE = (("sham", "four"), ("sham", "six"), ("sham", "both"), ("four", "both"), ("six", "both"),
             ("sham", "substitute"), ("sham", "permuted"))
SUBSTITUTE = (("substitute", "four"), ("substitute", "permuted"))
TIMES = ("0", "24", "96", "restored")


def flags(v):
    require(len(v) == 48 and all(type(a) is int and a in (0, 1) for a in v), "Bad strict families")
    return v


def contrast(left, right):
    delta = [x-y for x, y in zip(flags(left), flags(right))]
    rng = Random(7611)
    draws = sorted(sum(rng.choices(delta, k=48)) for _ in range(2000))
    return dict(delta=sum(delta), low=draws[49], high=draws[1949], retained=sum(left)-delta.count(1),
                gained=delta.count(1), lost=delta.count(-1))


def recover(sham, before, early, late):
    return sum(a*(1-b)*c*d for a, b, c, d in zip(*map(flags, (sham, before, early, late))))


def transitions():
    for a, b in IMMEDIATE:
        yield a, "0", b, "0"
    for t in ("0", "96"):
        for a, b in SUBSTITUTE:
            yield a, t, b, t
    for a in ARMS:
        for t in ("24", "96"):
            yield a, t, a, "0"
            if a != "sham":
                yield a, t, "sham", t
        yield a, "96", a, "24"
        yield a, "restored", a, "96"


def key(a, i, b, j):
    return f"{a}:{i}-{b}:{j}"


def gather(rows, panel):
    values = {}
    for a, run in zip(ARMS, rows, strict=True):
        for t, row in zip(TIMES, [*run["rows"], run["restored"]], strict=True):
            p = row["panels"][panel]
            v = flags(p.pop("private"))
            require(sum(v) == p["score"]["groups"], "Wrong strict total")
            values[a, t] = v
    comparisons = {key(a, i, b, j): contrast(values[a, i], values[b, j]) for a, i, b, j in transitions()}
    counts = {a: recover(values["sham", "0"], *(values[a, t] for t in TIMES[:3])) for a in ARMS}
    return dict(comparisons=comparisons, recovered=counts)


def assess(result, totals, controls):
    comps, recovered = result["comparisons"], result["recovered"]
    require(set(comps) == {key(*k) for k in transitions()} and set(recovered) == set(ARMS), "Wrong tests")
    for a, i, b, j in transitions():
        d = comps[key(a, i, b, j)]
        x, y = totals[a, i], totals[b, j]
        turnover(d, y, x)
        interval(d, x-y)

    eligible = controls and totals["sham", "0"] >= 44
    recovery = []
    for a in ARMS:
        damage = comps[key("sham", "0", a, "0")]["gained"] if a != "sham" else None
        early = comps[key(a, "24", a, "0")]
        late = comps[key(a, "96", a, "0")]
        stayed = comps[key(a, "96", a, "24")]["retained"]
        require(max(0, stayed-totals[a, "0"]+totals["sham", "0"]-48) <= recovered[a]
                <= min(stayed, early["gained"], late["gained"], totals["sham", "0"])
                and (damage is None or recovered[a] <= damage) and (a != "sham" or recovered[a] == 0),
                "Impossible recovery")
        if (eligible and recovered[a] >= 3 and min(totals[a, "24"], totals[a, "96"]) >= 44
                and min(early["low"], late["low"]) > 0):
            recovery.append(a)
    substitution = []
    for t in ("0", "96"):
        if (eligible and totals["substitute", t] >= 44 and all(comps[key(a, t, b, t)]["delta"] >= 3
                and comps[key(a, t, b, t)]["low"] > 0 for a, b in SUBSTITUTE)):
            substitution.append(t)
    return dict(eligible=eligible, recovery=recovery, substitution=substitution)


def initial(row, model, setup_s):
    # The empty interval still times zero_grad and the loop bookkeeping.
    require(row["step"] == 0 and row["model"] == model and row["interval"] is None
            and 0 <= row["train_s"] <= row["elapsed"]-setup_s-row["seconds"],
            "Wrong initial state or interval")


def check_run(run, ref, arm, practice, test):
    require(all(run[k] == ref[k] for k in ("seed", "cell", "mode", "endpoint", "model", "panel", "device",
                                          "torch", "batch")) and run["practice"] == practice
            and run["fresh"] == test and run["arm"] == arm and 0 < run["probe_s"] <= run["total_s"] <= 2700,
            "Wrong source or panel")
    proof = run["split"]
    rows = run["rows"]
    require((proof["split"], proof["step"]) == (1, 2) and len(bytes.fromhex(proof["model"])) == 32
            and tuple(x["step"] for x in rows) == STEPS and rows[0]["model"] == ref["model"]
            and run["restored"]["model"] == rows[-1]["model"] and run["setup_s"] > 0
            and run["preparation_s"] > 0 and rows[-1]["elapsed"]+run["restored"]["seconds"] <= run["probe_s"],
            "Wrong state or elapsed")
    ok = {k: True for k in PANELS}
    for t, row in zip(TIMES, [*rows, run["restored"]], strict=True):
        require(set(row["panels"]) == set(PANELS) and 0 <= row["fit"] <= 48 and row["seconds"] > 0
                and len(bytes.fromhex(row["model"])) == 32, "Bad probe")
        for name, p in row["panels"].items():
            require(set(p) == {"score", "controls", "margin", "top"} and
                    set(p["margin"]) == set(p["top"]) == {"original", *EDITS}
                    and all(isfinite(x) for x in p["margin"].values())
                    and all(0 <= x <= 48 for x in p["top"].values()), "Wrong edits")
            score(p["score"])
            c = p["controls"]
            require(set(c) == {"oracle", "constant", "permutation", "dynamic_wrong", "blind"}
                    and all(0 <= x <= 48 for x in c.values()), "Controls missing")
            ok[name] &= c["oracle"] == 48 and max(x for k, x in c.items() if k != "oracle") <= 2
    baseline = rows[0]["panels"]["old"]["score"]
    if arm == "sham":
        require(baseline == ref["free"] and rows[-1]["panels"] == run["restored"]["panels"], "Sham drift")
    if arm in ("four", "six"):
        block = "4" if arm == "four" else "6"
        require(baseline == ref["layers"][block]["removed"], "Removal drift")
    initial(rows[0], ref["model"], run["setup_s"])
    for a, b in zip(rows, rows[1:]):
        require(a["train_s"] < b["train_s"] and b["elapsed"]-a["elapsed"] >= b["train_s"]-a["train_s"]
                and len(b["interval"]) == 3 and all(isfinite(v) and v >= 0 for v in b["interval"]), "Bad update")
    return ok


def check(data, name, ref, practice, test):
    rows = data["runs"]
    require(set(data["results"]) == set(PANELS) and all(r["reader"] == name for r in rows), "Wrong reader")
    ok = [check_run(r, ref, a, practice, test) for r, a in zip(rows, ARMS, strict=True)]
    verdict = {}
    for panel in PANELS:
        totals = {(r["arm"], t): row["panels"][panel]["score"]["groups"]
                  for r in rows for t, row in zip(TIMES, [*r["rows"], r["restored"]], strict=True)}
        verdict[panel] = assess(data["results"][panel], totals, all(c[panel] for c in ok))
    return verdict


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("reader", choices=READERS)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    ref, = [r for r in references() if (r["mode"] if r["seed"] == 7311 else r["cell"]) == a.reader]
    practice, panel = fresh()
    pins = digest([x.tokens() for x in practice]), fingerprint(panel)
    if a.source:
        rows = [json.loads((a.source/f"{a.reader}-{arm}.json").read_bytes()) for arm in ARMS]
        data = dict(runs=rows, results={k: gather(rows, k) for k in PANELS})
        check(data, a.reader, ref, *pins)
        with a.path.open("x") as f:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    data = json.loads(a.path.read_bytes())
    print(check(data, a.reader, ref, *pins))
    for row in data["runs"]:
        print(row["arm"], [[v["panels"][k]["score"]["groups"] for v in [*row["rows"], row["restored"]]]
                           for k in PANELS], round(row["total_s"], 2))
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
