"""Local review of controlled conversation runs. Publish counts only."""

import argparse
import json
from pathlib import Path
from math import isfinite

from sss.records import digest
from sss.suites.ascii_school.move_dialogue import (
    ARMS, KINDS, STEPS, source, stream, weight, PIVOT, PLACES, VOCAB,
)

ARCH = ("sequence", "packet")
ROOT = Path(__file__).resolve().parents[2]/"docs/residual/structured-teaching/dialogue"
MEASURES = ("answer", "why", "joint")


def check(passed, label):
    if not passed:
        raise ValueError(label)


def lines(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def change(old, new):
    check(len(old) == len(new) == 48 and set(old+new) <= {0, 1}, "Bad family masks")
    return dict(kept=sum(a*b for a, b in zip(old, new)), new=sum(b > a for a, b in zip(old, new)),
                lost=sum(b < a for a, b in zip(old, new)))


def controls():
    _, groups, _ = source()
    ok = wrong = switched = constant = 0
    for g in groups:
        values = [row[42] for row in g]
        ok += int(all(len(row) == 62 and row[44] == row[61] for row in g))
        constant += int(all(v == values[0] for v in values))
        bad = [VOCAB[PLACES[0]]+(v-VOCAB[PLACES[0]]+1) % len(PLACES) for v in values]
        wrong += int(bad == values)
        switched += int(bad[0] != bad[1])
    return [ok, wrong, switched, constant]


def reduce(root):
    _, _, panels = source()
    folder = root/"out"
    result = dict(panels=panels, seed=7310, controls=controls(), language={}, moves={},
                  words=lines(folder/"words.jsonl"))
    order = digest(stream(7310, 1152))
    alignment = {}
    for arch in ARCH:
        head, *trace = lines(folder/f"pilot-{arch}.log")
        check(head["info"]["model"] == arch and head["info"]["parameters"] == 30482944
              and head["info"]["limits"] == [4096, 1024], "Language settings")
        info = [r for r in trace if "order" in r]
        check(info == alignment.setdefault("language", info), "Different corpus or windows")
        history = [dict(stage="start", step=0, seconds=0, validation=head["validation"])]
        history.extend({k: v for k, v in r.items() if k != "checkpoint"} for r in trace if "step" in r)
        result["language"][arch] = history
        arms = {}
        flags = {}
        for arm in ARMS:
            h, *rows = lines(folder/f"move-{arch}-{arm}/metrics.jsonl")
            check(h["arm"] == arm and (h["parent"], h["panels"], h["order"], h["schedule"]) ==
                  (trace[-1]["checkpoint"], panels, order, list(STEPS)) and
                  all(h[k] == v for k, v in head["info"].items()), "Different treatment")
            compact = []
            for row in rows:
                t = row["step"]
                entry = {k: row[k] for k in ("step", "elapsed", "peak", "fit", "fit_joint",
                                             "losses", "flips", "explanation_weight")}
                for key in MEASURES:
                    score = row[key]
                    bits = score["flags"]
                    flags[arm, t, key] = bits
                    check(sum(bits) == score["groups"], "Mismatched mask")
                    entry[key] = {k: score[k] for k in ("groups", "original", "items", "paired")}
                    if t >= PIVOT:
                        entry[key]["since_switch"] = change(flags[arm, PIVOT, key], bits)
                if "controls" in row:
                    entry["controls"] = row["controls"]
                compact.append(entry)
            arms[arm] = compact
        for arm in ARMS:
            for t in STEPS:
                if t <= 128 or (arm in ("early", "always", "reset") and t <= PIVOT):
                    for k in MEASURES:
                        check(flags[arm, t, k] == flags["early", t, k], "Unmatched prefix")
            for other in ("never", "always", "late"):
                arms[arm][-1]["answer"][f"vs_{other}"] = change(flags[other, 1152, "answer"],
                                                                flags[arm, 1152, "answer"])
        result["moves"][arch] = arms
    return verify(result)


def verify(data):
    check(data["controls"] == [48, 0, 48, 0] == controls(), "Oracle or wrong controls")
    check(source()[2] == data["panels"] and data["seed"] == 7310, "Bad panels")
    check(len(data["words"]) == 6, "Missing content checks")
    for arch in ARCH:
        history = data["language"][arch]
        expected = [("start", 0)] + [(part, t) for part, n in (("stories", 4096), ("dialogue", 1024))
                                    for t in (1, 32, 128, 256, 512, 1024, 2048, 4096) if t <= n]
        check([(r["stage"], r["step"]) for r in history] == expected and
              all(isfinite(v) and v > 0 for r in history for v in r["validation"].values()), "Loss")
        arms = data["moves"][arch]
        check(set(arms) == set(ARMS), "Missing branch")
        for arm, rows in arms.items():
            check([r["step"] for r in rows] == list(STEPS), "Incomplete")
            base = rows[STEPS.index(PIVOT)]
            for i, row in enumerate(rows):
                t = row["step"]
                check(0 <= row["fit_joint"] <= row["fit"] <= 768 and
                      row["explanation_weight"] == (weight(arm, t) if t else 0), "Training")
                check(row["elapsed"] > 0 and row["peak"] > 0, "Missing costs")
                if t <= 128 or (arm in ("always", "reset") and t <= PIVOT):
                    check(all(row[k] == arms["early"][i][k] for k in
                              ("answer", "joint", "why", "fit", "fit_joint", "flips", "losses")),
                          "Changed prefix")
                if t in (640, 1152):
                    check(row["controls"] == {"no_facts": [0, 0], "permuted": [0, 0]}, "Failed control")
                for field in MEASURES:
                    r = row[field]
                    check(0 <= r["groups"] <= r["original"] <= 48 and 8*r["groups"] <= r["items"] <= 384
                          and set(r["paired"]) == set(KINDS[1:]) and
                          all(r["groups"] <= v <= r["original"] for v in r["paired"].values()), "Counts")
                    if t >= PIVOT:
                        changes = [(base[field], r["since_switch"])]
                        if field == "answer" and t == 1152:
                            changes += [(arms[o][-1][field], r[f"vs_{o}"])
                                        for o in ("always", "never", "late")]
                        for old, c in changes:
                            check(min(c.values()) >= 0 and c["kept"]+c["new"] == r["groups"] and
                                  c["kept"]+c["lost"] == old["groups"] and sum(c.values()) <= 48,
                                  "Invalid transitions")
                check(all(row["joint"][v] <= min(row["answer"][v], row["why"][v])
                          for v in ("items", "groups", "original")), "Impossible intersection")
    return data


def audit():
    return verify(json.loads((ROOT/"measures.json").read_bytes()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    if args.source:
        print(json.dumps(reduce(args.source), allow_nan=False, separators=(",", ":")))
    else:
        for name, arms in audit()["moves"].items():
            for arm, rows in arms.items():
                r = rows[-1]
                print(name, arm, r["answer"]["groups"], r["why"]["items"], r["joint"]["groups"])
