"""Match aggregate composition diagnostics to previously sealed long endpoints."""

import argparse
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_chain import BRIDGES, DEPTHS, VIEWS, calls
from sss.suites.ascii_school.structured_teaching import panels
from .audit_structured_replication import require
from .structured_wave import PUBLIC, VALIDATION, audit as audit_wave


def sources(block):
    if block not in range(1, 9):
        raise ValueError("Unknown rotation")
    name = "wave.jsonl" if block == 1 else f"wave{block}.jsonl"
    runs = list(map(json.loads, PUBLIC.with_name(name).read_bytes().splitlines()))
    audit_wave(runs, block)
    return runs


def check_pairs(score):
    n = score["exact"]
    require(0 <= score["strict"] <= n <= 576 and set(score["edits"]) == set(VIEWS[1:]), "Invalid groups")
    for view, pair in score["edits"].items():
        both, flips = pair["both"], pair["flips"]
        require(score["strict"] <= both <= n and 0 <= flips <= 576
                and both <= (flips if view in ("key", "relation") else 576-flips), "Broken contrasts")


def check_interval(interval, expected):
    require(interval["delta"] == expected and -576 <= interval["low"] <= interval["high"] <= 576,
            "Changed paired interval")


def audit(records, block):
    tables = calls(panels()["validation"])
    panel = digest([v.tokens() for v in tables.values()])
    for r, source in zip(records, sources(block), strict=True):
        require(r["endpoint"] == source["endpoint"] and r["model"] == source["fresh"]["model"]
                and r["panel"] == panel and r["validation"] == VALIDATION and r["device"] == "cpu"
                and r["batch"] == 16 and 0 < r["read_s"] <= r["total_s"]
                and all(r[k] == source["design"][k] for k in ("seed", "cell", "mode")), "Wrong endpoint")
        one = r["one"]
        require(len(one["stages"]) == 4 and one["calls"] == len(tables)
                and all(0 <= one[k] <= one["malformed"] <= one["calls"] for k in ("invalid", "missing_stop"))
                and one["malformed"] <= one["invalid"]+one["missing_stop"], "Malformed count")
        for stage in one["stages"]:
            require(all(0 <= stage[k] <= one["calls"] for k in ("symbol", "native", "helper"))
                    and abs(stage["margin"]) < float("inf"), "Missing stage")
        initial = r["rows"][0]["strict_path"]
        for d, row in zip(DEPTHS, r["rows"], strict=True):
            primary, controls = row["free"], row["controls"]
            expected = {"solver", "constant", "wrong", "passthrough"}
            if d > 1:
                expected.update(BRIDGES)
            require(row["depth"] == d and row["logical_calls"] == 576*5*d and set(controls) == expected,
                    "Missing diagnostic")
            for score in (primary, *controls.values()):
                check_pairs(score)
            require(controls["solver"]["strict"] == 576 and controls["wrong"]["exact"] == 0
                    and not controls["constant"]["strict"] and not controls["passthrough"]["strict"],
                    "Invalid software controls")
            require(len(row["first_error"]) == d and min(row["first_error"]) >= 0
                    and sum(row["first_error"])+row["path"] == 576
                    and row["path"]+row["recovered"] == primary["exact"]
                    and 0 <= row["malformed"] <= 576-primary["exact"]
                    and 0 <= row["strict_path"] <= min(row["path"], primary["strict"])
                    and row["strict_path"] == initial-row["lost"]+row["gained"]
                    and 0 <= row["lost"] <= initial and 0 <= row["gained"] <= 576-initial, "Bad paths")
            require(set(row["order"]) <= {"equal", "different"}
                    and sum(v["n"] for v in row["order"].values()) == 288, "Unpaired order")
            for kind, v in row["order"].items():
                require(0 <= v["both"] <= v["n"] and 0 <= v["flips"] <= v["n"]
                        and v["both"] <= (v["flips"] if kind == "different" else v["n"]-v["flips"]),
                        "Incorrect order outcomes")
            check_interval(row["change"], row["strict_path"]-initial)
            if d == 1:
                require(not row["lost"] and not row["gained"] and not row["recovered"]
                        and row["strict_path"] == primary["strict"], "Single-call disagreement")
            else:
                check_interval(row["teacher_effect"], controls["teacher"]["strict"]-primary["strict"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--block", type=int, choices=range(1, 9), required=True)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        records = []
        for run in sources(a.block):
            d = run["design"]
            name = f'{d["seed"]}-{d["cell"]}-{d["mode"]}.json'
            records.append(json.loads((a.source/name).read_bytes()))
        audit(records, a.block)
        with a.path.open("x") as f:
            for r in records:
                print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    records = list(map(json.loads, a.path.read_bytes().splitlines()))
    audit(records, a.block)
    print(file_sha256(a.path))
    for r in records:
        print(r["seed"], r["cell"], r["mode"], round(r["read_s"], 1), round(r["total_s"], 1))
        for row in r["rows"]:
            print(row["depth"], row["free"]["strict"], row["strict_path"], row["change"],
                  row.get("teacher_effect"))


if __name__ == "__main__":
    main()
