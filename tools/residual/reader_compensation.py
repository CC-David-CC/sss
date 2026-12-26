"""Paired differences within and across exact replays of 30M read removal."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256

from sss.suites.ascii_school.reader_compensation import HISTORIES, WIRINGS, panel
from sss.suites.ascii_school.reader_recovery import READERS, fresh
from sss.suites.ascii_school.structured_replication import fingerprint
from .reader_binding import references
from .reader_exchange import EDITS, ROOT, score, turnover
from .reader_recovery import check as check_recovery
from .structured_smoke import turnover as changes
from .reader_recovery import flags, require


def differences(masks, totals=False):
    require(set(masks) == set(HISTORIES), "Missing training history")
    values = {}

    def subtract(key, left, right):
        values[key] = [a-b for a, b in zip(left, right, strict=True)]

    for h, probes in masks.items():
        require(set(probes) == set(WIRINGS), "Missing wiring")
        s, f, l, b = ([probes[k]] if totals else flags(probes[k]) for k in WIRINGS)
        subtract(h+"_four_loss", s, f)
        subtract(h+"_six_loss", s, l)
        subtract(h+"_six_without_four", f, b)
        subtract(h+"_interaction", values[h+"_six_without_four"], values[h+"_six_loss"])
    subtract("primary", values["four_six_without_four"], values["sham_six_loss"])
    subtract("restoration_cost", values["sham_four_loss"], values["four_four_loss"])
    return values


def summarize(masks, controls):
    values = differences(masks)
    counts = {h: {w: sum(row) for w, row in probes.items()} for h, probes in masks.items()}
    eligible = controls and min(counts[h][h] for h in HISTORIES) >= 44
    results = {}
    rng = Random(7686)
    samples = [rng.choices(range(48), k=48) for _ in range(2000)]
    for name, delta in values.items():
        draws = sorted(sum(delta[i] for i in s) for s in samples)
        results[name] = dict(delta=sum(delta), low=draws[49], high=draws[1949])
    decisions = {k: eligible and results[k]["delta"] >= 3 and results[k]["low"] > 0
                 for k in ("primary", "restoration_cost")}
    transitions = {h: {w: changes(probes[h], v) for w, v in probes.items()} for h, probes in masks.items()}
    return dict(counts=counts, eligible=eligible, effects=results, leads=decisions, transitions=transitions)


def verify_summary(result, counts, controls):
    require(result["counts"] == counts and set(result["transitions"]) == set(HISTORIES), "Changed counts")
    for h in HISTORIES:
        require(set(result["transitions"][h]) == set(WIRINGS), "Missing transitions")
        for w in WIRINGS:
            c = result["transitions"][h][w]
            turnover(c, counts[h][h], counts[h][w])
            if w == h:
                require(c["gained"] == 0, "Changed self")
    eligible = controls and min(counts[h][h] for h in HISTORIES) >= 44
    expected = differences(counts, totals=True)
    require(set(result["effects"]) == set(expected) and result["eligible"] == eligible, "Lost contrast")
    for k, (delta,) in expected.items():
        e = result["effects"][k]
        bound = 96 if k.endswith("interaction") or k in ("primary", "restoration_cost") else 48
        require(e["delta"] == delta and -bound <= e["low"] <= e["high"] <= bound, "Invalid effect")
    require(result["leads"] == {k: eligible and expected[k][0] >= 3 and result["effects"][k]["low"] > 0
                                for k in ("primary", "restoration_cost")}, "Changed gate")


PANELS = ("recovery", "new")


def check_runs(runs, reader, previous, pin, new):
    ok = dict.fromkeys(PANELS, True)
    for h, record in zip(HISTORIES, runs, strict=True):
        ref, = [r for r in previous["runs"] if r["arm"] == h]
        require(record["source"] == pin and record["new"] == new and record["reader"] == reader
                and record["history"] == h and set(record["results"]) == set(WIRINGS)
                and all(record[k] == ref[k] for k in ("model", "endpoint", "seed", "cell", "mode",
                                                       "panel", "device", "torch", "batch")), "Wrong replay")
        total = record["prepare_s"]+record["replay_s"]
        require(record["prepare_s"] > 0 and record["replay_s"] > 0, "Bad setup")
        for w, row in record["results"].items():
            total += row["seconds"]
            require(set(row["panels"]) == set(PANELS) and row["model"] == ref["rows"][-1]["model"]
                    and row["seconds"] > 0 and 0 <= row["fit"] <= 48, "Changed endpoint")
            for name, p in row["panels"].items():
                require(set(p) == {"score", "controls", "margin", "top"}
                        and set(p["margin"]) == set(p["top"]) == {"original", *EDITS}
                        and all(isfinite(x) for x in p["margin"].values())
                        and all(0 <= x <= 48 for x in p["top"].values()), "Wrong diagnostics")
                score(p["score"])
                c = p["controls"]
                require(set(c) == {"oracle", "blind", "constant", "dynamic_wrong", "permutation"}
                        and all(0 <= x <= 48 for x in c.values()), "Missing controls")
                ok[name] &= c["oracle"] == 48 and max(v for k, v in c.items() if k != "oracle") <= 2
            for wiring, prior in (("sham", ref["restored"]), (h, ref["rows"][-1])):
                if w == wiring:
                    require(prior["panels"]["fresh"] == row["panels"]["recovery"]
                            and row["fit"] == prior["fit"], "Prior scores changed")
        require(total <= record["probe_s"] <= record["total_s"] <= 2700, "Invalid costs")
    return ok


def audit(data, reader, previous, pin, new, reduce=False):
    runs = data["runs"]
    if reduce:
        masks = {p: {r["history"]: {w: flags(v["panels"][p].pop("private"))
                                     for w, v in r["results"].items()} for r in runs} for p in PANELS}
    ok = check_runs(runs, reader, previous, pin, new)
    if reduce:
        data["summary"] = {p: summarize(masks[p], ok[p]) for p in PANELS}
    require(set(data["summary"]) == set(PANELS), "Missing panel")
    for p in PANELS:
        counts = {r["history"]: {w: v["panels"][p]["score"]["groups"] for w, v in r["results"].items()}
                  for r in runs}
        verify_summary(data["summary"][p], counts, ok[p])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("reader", choices=READERS)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    path = ROOT/f"recover-{a.reader}.json"
    previous = json.loads(path.read_bytes())
    ref, = [r for r in references() if (r["mode"] if r["seed"] == 7311 else r["cell"]) == a.reader]
    practice, original = fresh()
    check_recovery(previous, a.reader, ref, digest([x.tokens() for x in practice]), fingerprint(original))
    args = (a.reader, previous, file_sha256(path), fingerprint(panel()))
    if a.source:
        result = dict(runs=[json.loads((a.source/f"{a.reader}-{h}.json").read_bytes()) for h in HISTORIES])
        audit(result, *args, reduce=True)
        with a.path.open("x") as f:
            print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=f)
    data = json.loads(a.path.read_bytes())
    audit(data, *args)
    for name, summary in data["summary"].items():
        print(name, summary["counts"], summary["effects"]["primary"], summary["leads"])
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
