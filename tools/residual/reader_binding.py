"""Compare separate weight and content swaps to the original whole-read experiment."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_exchange import EDITS, NUISANCE, RELEVANT, ROOT, audit as prior, interval, pair, score

ARMS = {"sham", "weights", "values", "both", "moved"}
ALIGN = ("values", "offset")


def references():
    data = json.loads((ROOT/"read-interventions.json").read_bytes())
    prior(data)
    return [r for r in data["exchange"] if not r["cell"].endswith("_shift")]


def doses(arms):
    for row in arms.values():
        require(row["l1"] == arms["sham"]["l1"] and len(row["l1"]) == 2
                and all(0 <= v <= 2.000001 for v in row["l1"])
                and len(row["relative"]) == 2 and all(isfinite(v) and v >= 0 for v in row["relative"]),
                "Changed distribution or displacement")
    require(arms["sham"]["relative"] == [0, 0] and arms["sham"]["flips"] == [0, 0],
            "Sham changed read")


def gains(record):
    edits, effects = record["edits"], record["contrast"]
    require(set(effects) == {*RELEVANT, *("aligned_minus_"+k for k in ALIGN)}, "Missing contrast")
    passing = True
    for k in RELEVANT:
        a, b = ("values", "weights") if k == "needed" else ("weights", "values")
        x, y = edits[k][a], edits[k][b]
        interval(effects[k], x["inherit"]-y["inherit"])
        passing &= (min(x["inherit"], y["retain"])*10 >= 9*48 and
                    effects[k]["delta"]*20 >= 48 and effects[k]["low"] > 0)
    order = edits["order"]
    right = order["aligned"]["inherit"]
    aligned = right*10 >= 9*48
    for k in ALIGN:
        effect = effects["aligned_minus_"+k]
        interval(effect, right-order[k]["inherit"])
        aligned &= effect["delta"]*20 >= 48 and effect["low"] > 0
    eligible = record["free"]["groups"]*10 >= 9*48 and all(
        v["groups"]*20 <= 48 for k, v in record["controls"].items() if k != "oracle")
    return dict(eligible=eligible, separate=eligible and passing, alignment=eligible and aligned)


def check(r, ref):
    require(all(r[k] == ref[k] for k in ("seed", "cell", "mode", "endpoint", "model", "panel",
                                        "device", "batch", "torch", "free"))
            and 0 < r["probe_s"] <= r["total_s"] <= 1800, "Reader or replay mismatch")
    require(set(r["controls"]) == set(ref["controls"]) | {"blind"}
            and all(r["controls"][k] == v for k, v in ref["controls"].items()), "Changed controls")
    score(r["controls"]["blind"])
    require(set(r["edits"]) == set(EDITS), "Missing edit")
    for k, arms in r["edits"].items():
        require(set(arms) == ARMS | ({"aligned", "offset"} if k == "order" else set()), "Missing arm")
        doses(arms)
        base = ref["free"]["edits"][k]["both"]
        for arm in arms.values():
            pair(arm, base, k in NUISANCE)
        require(arms["sham"]["retain"] == base and arms["sham"]["own"] ==
                [r["free"]["exact"], r["free"]["edits"][k]["correct"]], "Sham count mismatch")
        old = ref["layers"]["4"]["edits"][k]
        require(all(arms["both"][name] == v for name, v in old.items() if name != "margin"),
                "Different whole-read exchange")
    return gains(r)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = references()
    if a.source:
        rows = []
        for ref in refs:
            path = a.source/'{seed}-{cell}-{mode}.json'.format(**ref)
            require(path.stat().st_size <= 3_000_000, "Exceeded budget")
            item = json.loads(path.read_bytes())
            check(item, ref)
            rows.append(item)
        with a.path.open("x") as f:
            json.dump(rows, f, allow_nan=False, separators=(",", ":"))
    for row, ref in zip(json.loads(a.path.read_bytes()), refs, strict=True):
        print(row["seed"], row["cell"], row["mode"], check(row, ref))
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
