"""Validate paired first-symbol interventions against the frozen long-run measurements."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.structured_teaching import RELEVANT, NUISANCE
from .audit_structured_replication import require
from .reader_chain import sources
from .structured_wave import VALIDATION

CUTS = (2, 4, 6, 8)


def check_pair(r, nuisance):
    base, inherit, retain = r["base"], r["inherit"], r["retain"]
    require(0 <= base <= 48 and 0 <= r["inherit_given_correct"] <= min(base, inherit)
            and 0 <= r["retain_given_correct"] <= min(base, retain)
            and inherit-r["inherit_given_correct"] <= 48-base
            and retain-r["retain_given_correct"] <= 48-base, "Invalid conditioned pair")
    if nuisance:
        require(inherit == retain and r["inherit_given_correct"] == r["retain_given_correct"],
                "Not invariant")
    else:
        require(inherit+retain <= 48 and r["inherit_given_correct"]+r["retain_given_correct"] <= base,
                "Incompatible outcomes")
    for name in ("forward", "reverse"):
        s = r[name]
        require(0 <= s["flips"] <= 48 and 1 <= s["distinct"] <= 48 and retain <= s["original"] <= 48
                and inherit <= s["donor"] <= 48 and isfinite(s["donor_margin"])
                and isfinite(s["donor_minus_original"]), "Invalid direction")
        if nuisance:
            require(s["donor"] == s["original"] and s["donor_minus_original"] == 0., "Wrong targets")
        else:
            require(s["donor"]+s["original"] <= 48, "Same token for opposite labels")
    if r["block"] == 8:
        require(inherit == r["inherit_given_correct"] == base
                and r["forward"]["flips"] == r["reverse"]["flips"], "Bad final read")


def audit(results, block):
    for run, anchor in zip(results, sources(block), strict=True):
        require(run["panel"] == VALIDATION and run["device"] == "cpu" and run["batch"] == 8
                and run["endpoint"] == anchor["endpoint"] and run["model"] == anchor["rows"][-1]["model"]
                and 0 < run["probe_s"] <= run["total_s"]
                and all(run[k] == anchor["design"][k] for k in ("seed", "cell", "mode")),
                "Different frozen model")
        source = anchor["rows"][-1]["stages"][-1]
        b = run["behavior"]
        require(b["count"] == 48 and b["groups"] == b["common"]["complete"]
                and 0 <= b["groups"] <= b["exact"] <= b["stop"] <= 48
                and run["cpu_minus_gpu"] == {k: b[k]-source[k] for k in ("exact", "groups", "stop", "unique")},
                "Mismatched free run")
        edits = run["edits"]
        require(set(edits) == set(b["edits"]) == set(RELEVANT+NUISANCE), "Missing edit")
        for name, item in edits.items():
            rows, delta = item["cuts"], item["change"]
            require(tuple(r["block"] for r in rows) == CUTS and len({r["base"] for r in rows}) == 1
                    and rows[0]["base"] >= b["edits"][name]["both"]
                    and rows[2]["inherit"]-rows[0]["inherit"] == delta["delta"]
                    and -48 <= delta["low"] <= delta["high"] <= 48, "Wrong matched change")
            for row in rows:
                check_pair(row, name in NUISANCE)
        eligible = next((cut for j, cut in enumerate(CUTS[:-1]) if all(
            min(z["cuts"][j]["base"], z["cuts"][j]["inherit"]) >= 44 for z in edits.values())), None)
        require(eligible == run["first_eligible"], "Bad gate")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--block", type=int, choices=(1, 2, 3), required=True)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        results = []
        for run in sources(a.block):
            d = run["design"]
            name = f'{d["seed"]}-{d["cell"]}-{d["mode"]}.json'
            results.append(json.loads((a.source/name).read_bytes()))
        audit(results, a.block)
        with a.path.open("x") as f:
            for r in results:
                print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=f)
    results = list(map(json.loads, a.path.read_bytes().splitlines()))
    audit(results, a.block)
    print(file_sha256(a.path))
    for r in results:
        print(r["seed"], r["cell"], r["mode"], r["cpu_minus_gpu"], r["first_eligible"])
        for name, data in r["edits"].items():
            print(name, data["cuts"][0]["base"], [z["inherit"] for z in data["cuts"]], data["change"])


if __name__ == "__main__":
    main()
