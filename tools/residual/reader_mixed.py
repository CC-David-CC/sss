"""Rebuild mixed role controls, check endpoint identity and audit every demand."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_mixed import groups, audit as oracle
from sss.suites.ascii_school.reader_transfer import VARIANTS
from .reader_evidence import check_score
from .reader_grounding import audit as grounding, layout
from .reader_readback import MODES, read


def validate_demand(demand, exact):
    if set(demand) != {"base", "extra"} or sum(p["exact"] for p in demand.values()) != exact:
        raise ValueError("Wrong original split")
    for key, p in demand.items():
        if (p["n"] != 96 or p["base"]+p["extra"]+p["other"] != 96 or not isfinite(p["margin"])
                or any(type(p[k]) != int or not 0 <= p[k] <= 96 for k in ("base", "extra", "other"))
                or not 0 <= p["exact"] <= p[key]):
            raise ValueError("Invalid prediction counts")


def validate(r, seed):
    data = groups(seed)
    n = len(data)
    if (r["panel"] != digest([g[k].tokens() for g in data for k in VARIANTS])
            or r["controls"] != oracle(data, seed) or set(r["reads"]) != set(MODES)
            or set(r["demand"]) != set(MODES) | {"free"} or set(r["direct"]) != {"hard", "helper"}
            or min(r["free_s"], r["choose_s"]) <= 0
            or any(not 0 <= r[k] <= 7*n for k in ("native_ties", "helper_ties"))):
        raise ValueError("Different mixed probe")
    for score in (r["free"], *r["direct"].values()):
        check_score(score, n)
    validate_demand(r["demand"]["free"], r["free"]["exact"])
    base = r["free"]["strict"]
    for method, candidate in r["reads"].items():
        current, d = candidate["score"], candidate["change"]
        check_score(current, n)
        validate_demand(r["demand"][method], current["exact"])
        if (min(d.values()) < 0 or sum(d.values()) > n or d["retained"]+d["lost"] != base
                or d["retained"]+d["gained"] != current["strict"] or candidate["seconds"] <= 0):
            raise ValueError("Invalid transition")
    delta = r["delta"]
    d = r["reads"]["hard"]["change"]
    if (len(delta) != 12 or any(type(x) != int or abs(x) > 16 for x in delta)
            or sum(delta) != d["gained"]-d["lost"] or sum(map(abs, delta)) > d["gained"]+d["lost"]):
        raise ValueError("Different paired contrast")


def audit(rows, sources, block):
    grounding(sources, block)
    for r, old, key in zip(rows, sources, layout(block), strict=True):
        if ((r["seed"], r["cell"], r["curriculum"]) != key or old["sha256"] != r["endpoint"]
                or r["model"] != old["rows"][-1]["model"] or r["device"] != "cpu" or r["batch"] != 64
                or r["torch"] != old["design"]["torch"] or min(r["setup_s"], r["probe_s"]) <= 0
                or r["setup_s"]+r["probe_s"] > r["total_s"]):
            raise ValueError("Different frozen reader")
        validate(r["scores"], r["seed"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("anchors", type=Path)
    p.add_argument("--block", type=int, choices=range(1, 5), required=True)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    anchors = read(a.anchors)
    if a.source:
        rows = [json.loads((a.source/f"{s}-{c}-{m}.json").read_bytes()) for s, c, m in layout(a.block)]
        audit(rows, anchors, a.block)
        with a.path.open("x") as stream:
            for r in rows:
                print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=stream)
    data = read(a.path)
    audit(data, anchors, a.block)
    print(file_sha256(a.path))
    for r in data:
        z = r["scores"]
        print(r["seed"], r["curriculum"], z["free"]["strict"],
              *(z["reads"][k]["score"]["strict"] for k in MODES), round(r["total_s"], 2))
        for method in ("free", "hard"):
            print(method, z["demand"][method])


if __name__ == "__main__":
    main()
