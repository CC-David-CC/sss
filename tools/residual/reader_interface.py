"""Bind recoded validation results to the recorded free reader measurements."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from .reader_evidence import check_score
from .reader_matrix import summary

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer"
PAIR = "69fc0c6a8dc70e6d0ee27a60db3c2290fc6a0187bfeae81ee8963d7dd0126aae"


def check_panel(panel, n, copy, rotated):
    names = {"free"}
    if rotated:
        names.add("broken")
    if not copy:
        names.update(("oracle", "wrong", "higher", "lower", "ties"))
        for j in range(4):
            names.add(f"stage{j}")
            names.update(f"{kind}{j}{suffix}" for kind in ("native", "helper") for suffix in ("", "_other"))
    if set(panel) != names:
        raise ValueError("Missing intervention")
    for key in names-{"ties"}:
        check_score(panel[key], n)
    if not copy:
        if (not 0 <= panel["ties"] <= n*7 or panel["oracle"]["strict"] != n or panel["wrong"]["exact"]
                or panel["stage3"] != panel["free"]):
            raise ValueError("Extraction or diagonal failed")
        for j in range(4):
            for kind in ("native", "helper"):
                a, b = [panel[f"{kind}{j}{s}"] for s in ("", "_other")]
                if a["exact"]+b["exact"] != n or a["common"]["exact"]+b["common"]["exact"] != 7*n:
                    raise ValueError("Wrong opposite row")
    if rotated and panel["free"]["common"]["exact"]+panel["broken"]["common"]["exact"] > 7*n:
        raise ValueError("Broken decoder is not a derangement")


def check(row, run):
    d = run["design"]
    final = run["rows"][-1]
    copy = d["cell"].endswith("_copy")
    if (row["seed"] != d["seed"] or row["cell"] != d["cell"] or row["elapsed"] <= 0
            or row["checkpoint"] != run["sha256"] or row["model"] != final["model"]):
        raise ValueError("Unmatched model")
    data = row["results"]
    for name, n in (("pairs", 192), ("atoms", 48)):
        check_panel(data[name], n, copy, False)
        for j, old in enumerate(final["validation"][name]["stages"]):
            now = data[name]["free" if copy else f"stage{j}"]
            if any(old[k] != now[k] for k in ("common", "exact", "stop", "strict")) or any(
                v != old["edits"][k][metric] for k, edit in now["edits"].items() for metric, v in edit.items()
            ):
                raise ValueError("Changed raw response")
    if len(data["rotations"]) != 3:
        raise ValueError("Incomplete rotations")
    for recoded in data["rotations"]:
        check_panel(recoded, 48, copy, True)
    familiar = data["pairs"]["free"]["strict"]
    raw = data["atoms"]["free"]["strict"]
    recoded, broken = [sum(p[k]["strict"] for p in data["rotations"]) for k in ("free", "broken")]
    reference = familiar*100 >= 95*192
    rescued = recoded*100 >= 90*144 and recoded-max(broken, 3*raw) >= 72
    return dict(reference=reference, rescue_margin=rescued, eligible=reference and rescued)


def audit(rows):
    path = ROOT/"paired/curves.jsonl"
    if file_sha256(path) != PAIR:
        raise ValueError("Unknown paired evidence")
    runs = list(map(json.loads, path.read_bytes().splitlines()))
    summary(runs)
    return [check(r, base) for r, base in zip(rows, runs, strict=True)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    if args.source:
        runs = map(json.loads, (ROOT/"paired/curves.jsonl").read_bytes().splitlines())
        rows = [json.loads((args.source/f'{d["seed"]}-{d["cell"]}.json').read_bytes())
                for d in (r["design"] for r in runs)]
        audit(rows)
        with args.report.open("x") as f:
            for row in rows:
                print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=f)
    rows = list(map(json.loads, args.report.read_bytes().splitlines()))
    flags = audit(rows)
    print(file_sha256(args.report))
    for row, flag in zip(rows, flags, strict=True):
        print(row["seed"], row["cell"], flag)


if __name__ == "__main__":
    main()
