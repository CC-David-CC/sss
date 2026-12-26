"""Bind the two frozen, 48-family attention diagnostics to their training receipts."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT
from .audit_structured_replication import require
from .reader_chain import sources
from .reader_credit import audit as audit_credit, cells
from .structured_wave import VALIDATION

EDITS = RELEVANT+NUISANCE
FIELDS = ("source", "relation", "destination", "payload")
MODES = ("free", "sham", *FIELDS, "moved")
ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired"


def parents():
    runs = list(map(json.loads, (ROOT/"credit-route.jsonl").read_bytes().splitlines()))
    audit_credit(runs, "route")
    pins = {(7611, cell, "single"): (run["sha256"], run["rows"][-1]["model"])
            for cell, run in zip(cells("route"), runs, strict=True)}
    for wave, mode in ((1, "repeat"), (3, "new")):
        r = sources(wave)[0]
        pins[7311, "packet_on", mode] = r["endpoint"], r["fresh"]["model"]
    return pins


def score(r):
    common, edits = r["common"], r["edits"]
    require(r["count"] == common["families"] == 48 and common["total"] == 384
            and common["complete"] == r["groups"] and 0 <= r["groups"] <= r["exact"] <= r["stop"] <= 48
            and set(edits) == set(EDITS) and common["exact"] == r["exact"]+sum(
                x["correct"] for x in edits.values()), "Bad census")
    for kind, names in (("relevant", RELEVANT), ("nuisance", NUISANCE)):
        for name in names:
            x = edits[name]
            require(0 <= x["flips"] <= 48 and r["groups"] <= x["both"] <= r["exact"]
                    and x["both"] <= x["correct"] <= 48 and x["both"] >= x["correct"]+r["exact"]-48
                    and x["both"] <= (x["flips"] if name in RELEVANT else 48-x["flips"]), "Impossible edit")
        require(common[kind] == dict(pairs=48*len(names), both=sum(edits[k]["both"] for k in names),
                                     flips=sum(edits[k]["flips"] for k in names)), "Changed pairs")


def turnover(change, old, new):
    a, b, c = (change[k] for k in ("retained", "lost", "gained"))
    require(min(a, b, c) >= 0 and a+b+c <= 48 and a+b == old and a+c == new, "Wrong turnover")


def interval(item, delta):
    require(item["delta"] == delta and -48 <= item["low"] <= item["high"] <= 48, "Wrong interval")


def pair(r, base, nuisance):
    a, b = r["inherit"], r["retain"]
    require(r["base"] == base and len(r["margin"]) == 2 and all(map(isfinite, r["margin"]))
            and len(r["flips"]) == 2 and all(0 <= x <= 48 for x in r["flips"]), "Wrong pair")
    for key, name in (("inherit", "donor"), ("retain", "own")):
        x, y = r[name]
        n, m = r[key], r[key+"_given_correct"]
        require(0 <= m <= min(n, base) and n-m <= 48-base and n <= min(x, y) and max(x, y) <= 48
                and x+y-n <= 48, "Invalid directional count")
    if nuisance:
        require(a == b and r["own"] == r["donor"]
                and r["inherit_given_correct"] == r["retain_given_correct"], "Different targets")
    else:
        require(a+b <= 48 and r["inherit_given_correct"]+r["retain_given_correct"] <= base
                and all(x+y <= 48 for x, y in zip(r["donor"], r["own"], strict=True))
                and min(r["flips"]) >= r["inherit_given_correct"], "Incompatible answers")


def exchange(r):
    free, layers = r["free"], r["layers"]
    score(free)
    require(set(layers) == {"2", "4", "6"} and set(r["contrast"]) == set(RELEVANT), "Missing block")
    for layer in layers.values():
        require(layer["identity"] == free and set(layer["edits"]) == set(EDITS), "Sham or edits changed")
        score(layer["removed"])
        turnover(layer["turnover"], free["groups"], layer["removed"]["groups"])
        for k in EDITS:
            pair(layer["edits"][k], free["edits"][k]["both"], k in NUISANCE)
    for k in RELEVANT:
        interval(r["contrast"][k], layers["4"]["edits"][k]["inherit"]-layers["2"]["edits"][k]["inherit"])


def field(r):
    mass, records = r["mass"], r["records"]
    require(tuple(mass["fields"]) == FIELDS and mass["moved_matches"] == 1
            and len(mass["all_rows"]) == len(mass["support"]) == 4
            and abs(sum(mass["all_rows"])+mass["outside"]-1) < 1e-6 and mass["outside"] >= -1e-6
            and all(0 <= a <= b <= 1.000001 for a, b in zip(mass["support"], mass["all_rows"], strict=True)),
            "Bad attention census")
    require(set(records) == set(MODES) and set(r["payload_minus"]) == set(MODES)-{"payload"}
            and records["free"]["score"] == records["sham"]["score"], "Changed identity")
    if r["cell"].startswith("packet"):
        require(records["free"]["score"] == records["payload"]["score"]
                and abs(mass["all_rows"][3]-1) < 1e-6, "Wrong packet identity")
    for name, record in records.items():
        score(record["score"])
        require(record["seconds"] > 0 and set(record["margin"]) == {"original", *EDITS}
                and all(map(isfinite, record["margin"].values())), "Missing margins")
        if name != "payload":
            old, new = record["score"]["groups"], records["payload"]["score"]["groups"]
            turnover(r["payload_minus"][name], old, new)
            interval(r["payload_minus"][name], new-old)


def audit(data):
    pins = parents()
    free = {}
    for kind, check in (("exchange", exchange), ("field", field)):
        names = [k for k in pins if kind == "exchange" or k[0] == 7611]
        for key, r in zip(names, data[kind], strict=True):
            require((r["seed"], r["cell"], r["mode"]) == key and pins[key] == (r["endpoint"], r["model"])
                    and r["panel"] == VALIDATION and r["device"] == "cpu" and r["batch"] == 8
                    and 0 < r["probe_s"] <= r["total_s"] <= 1800, "Changed reader")
            require({k: v["groups"] for k, v in r["controls"].items()} ==
                    dict(oracle=48, dynamic_wrong=0, permutation=0, constant=0), "Bad control")
            for v in r["controls"].values():
                score(v)
            check(r)
            if kind == "exchange":
                free[key] = r["free"]
            else:
                require(free[key] == r["records"]["free"]["score"], "Different free generation")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--exchange", type=Path)
    p.add_argument("--field", type=Path)
    a = p.parse_args()
    if a.exchange or a.field:
        if not (a.exchange and a.field):
            p.error("Supply both directories")
        data = {}
        for kind in ("exchange", "field"):
            data[kind] = [json.loads((getattr(a, kind)/f"{seed}-{cell}-{mode}.json").read_bytes())
                          for seed, cell, mode in parents() if seed == 7611 or kind == "exchange"]
        audit(data)
        with a.path.open("x") as f:
            json.dump(data, f, allow_nan=False, separators=(",", ":"))
            print(file=f)
    data = json.loads(a.path.read_bytes())
    audit(data)
    print(file_sha256(a.path))
    for r in data["exchange"]:
        print(r["cell"], r["mode"], r["free"]["groups"],
              [r["layers"][k]["removed"]["groups"] for k in ("2", "4", "6")], r["contrast"])
    for r in data["field"]:
        print(r["cell"], r["mass"]["support"], [r["records"][k]["score"]["groups"] for k in MODES])


if __name__ == "__main__":
    main()
