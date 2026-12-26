"""Check second-pass neural answers separately from direct symbol extraction."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .reader_evidence import check_score
from .reader_grounding import SIZE, audit as grounding, layout, references

MODES = ("hard", "soft", "helper", "reverse", "helper_reverse", "equal", "first", "oracle", "wrong")


def check(r, original, seed, name):
    n = SIZE[name]
    if ((r["panel"], r["controls"]) != references(seed, "validation")[name]
            or r["panel"] != original["panel"] or set(r["reads"]) != set(MODES)
            or set(r["direct"]) != {"hard", "helper"} or min(r["free_s"], r["choose_s"]) <= 0
            or any(not 0 <= r[k] <= 7*n for k in ("native_ties", "helper_ties"))):
        raise ValueError("Wrong probe")
    check_score(r["free"], n)
    for row in r["direct"].values():
        check_score(row, n)
    base = r["free"]["strict"]
    for method, read in r["reads"].items():
        d, row = read["change"], read["score"]
        check_score(row, n)
        if (read["seconds"] <= 0 or min(d.values()) < 0 or sum(d.values()) > n
                or d["retained"]+d["lost"] != base or d["retained"]+d["gained"] != row["strict"]):
            raise ValueError("Impossible rescue")
        if method == "hard":
            bins = r["delta"]
            if (len(bins)*16 != n or any(type(x) != int or abs(x) > 16 for x in bins)
                    or sum(bins) != row["strict"]-base or sum(map(abs, bins)) > d["gained"]+d["lost"]):
                raise ValueError("Wrong primary contrast")
    diffs = {}
    for key in ("free", "oracle", "wrong"):
        cpu = r["free"] if key == "free" else r["reads"][key]["score"]
        gpu = original["stages"][-1] if key == "free" else original["patches"][key]
        diffs[key] = {k: cpu[k]-gpu[k] for k in ("exact", "strict", "stop")}
    if diffs != r["gpu_disagreement"]:
        raise ValueError("Wrong replay comparison")


def audit(data, sources, block):
    grounding(sources, block)
    for row, anchor, (seed, cell, mode) in zip(data, sources, layout(block), strict=True):
        last = anchor["rows"][-1]
        if ((row["seed"], row["cell"], row["curriculum"]) != (seed, cell, mode)
                or row["endpoint"] != anchor["sha256"] or row["model"] != last["model"]
                or row["torch"] != anchor["design"]["torch"] or row["device"] != "cpu"
                or row["batch"] != 64 or set(row["results"]) != {"base", "extra"}
                or not 0 < row["setup_s"] < row["total_s"]):
            raise ValueError("Wrong frozen reader")
        cost = row["setup_s"]
        for name, r in row["results"].items():
            check(r, last["validation"][name], seed, name)
            cost += r["free_s"]+r["choose_s"]+sum(z["seconds"] for z in r["reads"].values())
        if cost > row["total_s"]:
            raise ValueError("Probe time mismatch")


def read(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("anchors", type=Path)
    p.add_argument("--block", type=int, choices=range(1, 5), required=True)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    anchors = read(a.anchors)
    if a.source:
        data = [json.loads((a.source/f"{s}-{c}-{m}.json").read_bytes()) for s, c, m in layout(a.block)]
        audit(data, anchors, a.block)
        with a.path.open("x") as out:
            for r in data:
                print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=out)
    data = read(a.path)
    audit(data, anchors, a.block)
    print(file_sha256(a.path))
    for row in data:
        for name, r in row["results"].items():
            print(row["seed"], row["curriculum"], name, r["free"]["strict"],
                  *(r["reads"][k]["score"]["strict"] for k in MODES), round(r["free_s"], 2),
                  round(r["reads"]["hard"]["seconds"]+r["choose_s"], 2))


if __name__ == "__main__":
    main()
