"""Reduce completed two-read development screens without individual answer masks."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_compose import OMIT, STEPS, schedule, tables, training
from .audit_structured_replication import require

CELLS = tuple(f"{arch}_{name}" for name in ("single", "off", "correct", "shuffled")
              for arch in ("packet", "sequence"))
CONTROLS = {"solver", "constant", "identity", "first", "last", "reversed", "fixed", "blind", "shifted"}


def check_score(s, n, single):
    common = s["common"]
    require(0 <= s["strict"] <= s["exact"] <= s["stop"] <= n and common["families"] == n
            and common["complete"] == s["strict"] and common["total"] == n*(5 if single else 6)
            and 0 <= common["exact"] <= common["total"], "Bad family score")
    for name, keys in (("relevant", ("key", "first") if single else ("key", "first", "second")),
                       ("nuisance", ("order", "alternative"))):
        pairs = [s["edits"][key] for key in keys]
        require(common[name] == dict(pairs=n*len(keys), both=sum(t["both"] for t in pairs),
                                     flips=sum(t["flips"] for t in pairs)), "Inconsistent pairs")
        for t in pairs:
            require(0 <= t["flips"] <= n and s["strict"] <= t["both"] <= s["exact"]
                    and t["both"] <= (t["flips"] if name == "relevant" else n-t["flips"]),
                    "Impossible pair")


def turnover(first, last):
    require(len(first) == len(last) and set(first+last) <= {0, 1}, "Invalid masks")
    count = sum(a*b for a, b in zip(first, last, strict=True))
    return dict(retained=count, lost=sum(first)-count, gained=sum(last)-count)


def reduce(root, cell):
    folder = root/cell
    result = json.loads((folder/"run.json").read_bytes())
    previous = {}
    for row in result["rows"]:
        require(row == json.loads((folder/f'step-{row["step"]}.json').read_bytes()), "Different reading")
        for split, panel in row["scores"].items():
            for k, item in panel["cells"].items():
                mask = item.pop("groups")
                require(len(mask) == item["stages"][-1]["common"]["families"]
                        and sum(mask) == item["stages"][-1]["strict"], "Unbound masks")
                if (split, k) in previous:
                    item["change"] = turnover(previous[split, k], mask)
                previous[split, k] = mask
    return result


def check(run, cell, data):
    cfg, rows = run["design"], run["rows"]
    single = cell.endswith("single")
    require(cfg["cell"] == cell and cfg["seed"] == 7610 and tuple(cfg["omitted"]) == OMIT
            and cfg["parameters"] == 30451712 and cfg["tokens"] == 460800 and cfg["device"] == "cuda"
            and cfg["practice"] == digest([r.inputs() for r in training(data, single)])
            and cfg["order"] == digest(schedule(single)) and cfg["tables"] == digest(data)
            and cfg["initial"] == rows[0]["model"] and cfg["restart"]["step"] == 2
            and cfg["restart"]["split"] == 1 and run["peak"] > 0 and run["setup_s"] > 0
            and tuple(cfg["steps"]) == tuple(r["step"] for r in rows) == STEPS, "Design mismatch")
    for i, row in enumerate(rows):
        require(set(row["scores"]) == set(data) and row["probe_s"] > 0
                and 0 <= row["train_s"] < row["elapsed"] <= run["elapsed"]
                and (row["interval"] is None if i == 0 else
                     len(row["interval"]) == 5 and all(isfinite(x) for x in row["interval"])
                     and all(0 <= x <= 1 for x in row["interval"][-2:])
                     and row["train_s"] > rows[i-1]["train_s"]), "Missing interval")
        for split, panel in row["scores"].items():
            base = len(data[split])*12
            require(panel["calls"] == base*(4 if single else 8)
                    and set(panel["cells"]) == ({"familiar"} if single else {"familiar", "omitted"}),
                    "Wrong instruction census")
            if not single:
                order = panel["order"]
                require(set(order) == {"equal", "different"} and sum(v["n"] for v in order.values()) == base,
                        "Unmatched program order")
                for name, r in order.items():
                    require(0 <= r["flips"] <= r["n"]
                            and 0 <= r["both"] <= (r["flips"] if name == "different" else r["n"]-r["flips"]),
                            "Changed order control")
            for key, v in panel["cells"].items():
                n = base*(2 if single else 1 if key == "omitted" else 3)
                controls, stages = v["controls"], v["stages"]
                require("groups" not in v and set(controls) == CONTROLS and len(stages) == 4,
                        "Missing measurements")
                for score in [*controls.values(), *stages]:
                    check_score(score, n, single)
                require(controls["solver"]["strict"] == n and not controls["constant"]["strict"]
                        and not controls["blind"]["strict"], "Bad controls")
                for stage in stages:
                    require(all(len(stage[k]) == 2 and all(0 <= x <= n for x in stage[k])
                                for k in ("helper", "native"))
                            and len(stage["mass"]) == 2 and all(0 <= x <= 1.000001 for x in stage["mass"])
                            and 0 <= stage["repeated"]["exact"] <= stage["repeated"]["n"] <= n
                            and isfinite(stage["loss"]) and isfinite(stage["margin"]), "Invalid stage")
                if i:
                    old = rows[i-1]["scores"][split]["cells"][key]
                    t = v["change"]
                    require(min(t.values()) >= 0 and t["lost"]+t["retained"] == old["stages"][-1]["strict"]
                            and t["retained"]+t["gained"] == stages[-1]["strict"], "Wrong turnover")


def audit(records, cells=CELLS):
    data = tables()
    for cell, run in zip(cells, records, strict=True):
        check(run, cell, data)
    require(len({r["design"]["initial"] for r in records}) == 1, "Unmatched initialization")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--positives", action="store_true")
    a = p.parse_args()
    cells = CELLS[:2] if a.positives else CELLS
    if a.source:
        records = [reduce(a.source, cell) for cell in cells]
        audit(records, cells)
        with a.path.open("x") as f:
            for record in records:
                print(json.dumps(record, allow_nan=False, separators=(",", ":")), file=f)
    records = list(map(json.loads, a.path.read_bytes().splitlines()))
    audit(records, cells)
    print(file_sha256(a.path))
    for r in records:
        print(r["design"]["cell"], round(r["elapsed"], 1))
        for name, c in r["rows"][-1]["scores"]["validation"]["cells"].items():
            print(name, c["stages"][-1]["exact"], c["stages"][-1]["strict"], c["change"])


if __name__ == "__main__":
    main()
