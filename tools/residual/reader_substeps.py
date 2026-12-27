"""Check staged one-step receipts and strip all per-example flags before export."""

import argparse
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_address import SEEDS
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import READINGS, batches, panels
from .reader_compose import check_score, require, turnover

SIZES = {"practice": 1536, "validation": 1152, "fresh": 1152}
CONFLICTS = {"practice": 1424, "validation": 1054, "fresh": 1072}
STEPS = tuple(step for step in READINGS if step <= 12288)


@lru_cache(maxsize=1)
def pins():
    data = panels()
    return digest(data), digest([r.inputs() for r in training(data, True)])


def aggregates(item, previous, path=()):
    """Replace private membership vectors, retaining overlaps within like tests."""
    if isinstance(item, list):
        for i, sub in enumerate(item):
            aggregates(sub, previous, (*path, i))
    if not isinstance(item, dict):
        return
    if "groups" in item:
        mask = item.pop("groups")
        require(mask and all(type(v) is int and v in (0, 1) for v in mask), "Bad membership")
        item["membership"] = dict(n=len(mask), strict=sum(mask))
        if path in previous:
            item["change"] = turnover(previous[path], mask)
        previous[path] = mask
    for k, sub in item.items():
        aggregates(sub, previous, (*path, k))


def check_cell(cell, n, single):
    stages = cell["stages"]
    require(len(stages) == 4 and cell["membership"] == dict(n=n, strict=stages[-1]["strict"]),
            "Strict count disagrees")
    controls = cell["controls"]
    require({"constant", "identity", "solver", "blind", "shifted"} <= set(controls)
            and controls["solver"]["strict"] == n and controls["blind"]["strict"] == 0
            and controls["constant"]["strict"] == 0, "Control failure")
    for score in [*stages, *controls.values()]:
        check_score(score, n, single)
    if not single:
        return
    for s in stages:
        p = s["parts"]
        require(0 <= p["row"] == s["native"][0] <= min(p["key"], p["operation"])
                and max(p["key"], p["operation"]) <= n
                and s["exact"]+p["stop_only"] == s["stop"]
                and s["exact"]+p["symbol_only"] == p["symbol"]
                and p["symbol"]+p["stop_only"]+p["neither"] == n
                and 0 <= p["exact_right"] <= p["row"]
                and 0 <= p["exact_missed"] <= n-p["row"]
                and p["exact_right"]+p["exact_missed"] == s["exact"], "Bad read decomposition")
        for name, pair in s["edits"].items():
            q = p["pairs"][name]
            require(0 <= q["symbol_flips"] <= pair["flips"] and pair["both"] <= q["symbol_both"] <= p["symbol"],
                    "Edit accounting changed")
    gate = cell["block4"]
    require(gate["right"] == stages[1]["native"][0] and 0 <= gate["right_exact"] <= gate["right"]
            and 0 <= gate["missed_exact"] <= n-gate["right"]
            and gate["right_exact"]+gate["missed_exact"] == stages[-1]["exact"], "Broken row gate")


def check_boundary(panel, split):
    n = SIZES[split]
    for name, m in (("conflict", CONFLICTS[split]), ("coincide", n-CONFLICTS[split])):
        selection = panel["selection"][name]
        require(selection["membership"]["n"] == selection["n"] == m
                and 0 <= selection["membership"]["strict"] <= selection["both"] <= m
                and 0 <= selection["agree"] <= m and 0 <= selection["changed"] <= m
                and selection["both"] <= (selection["changed"] if name == "conflict"
                                           else m-selection["changed"]), "Broken field selection")
    require(set(panel["reuse"]) == {"26", "30"}, "Missing bridge")
    for name, m in (("familiar", 3*n//2), ("omitted", n//2)):
        check_cell(panel["native"]["cells"][name], m, False)
        for reuse in panel["reuse"].values():
            require(set(reuse) == {"free", "shift", "original"}, "Missing reuse control")
            for mode, results in reuse.items():
                row = results[name]
                check_score(row, m, False)
                require(row["membership"]["n"] == m
                        and 0 <= row["membership"]["strict"] <= row["strict"]
                        and row["membership"]["strict"] <= row["both"] <= row["exact"]
                        and row["both"]+row["lost_after_first"] == row["first"]
                        and 0 <= row["both"] <= row["first"] <= row["valid"] <= m
                        and (mode == "original" or row["exact"] <= row["valid"]), "Bad second-call path")


def verify(run):
    cfg, rows = run["design"], run["rows"]
    seed = cfg["seed"]
    require(seed in SEEDS and cfg["arch"] in ("packet", "sequence") and cfg["schedule"] == "staged"
            and cfg["start"] == 0 and cfg["parameters"] == 30451712 and not cfg["mini"]
            and cfg["device"] == "cuda" and cfg["recompute"] == [1, 2, 3, 5]
            and cfg["tokens"] == 12288*800 and tuple(cfg["steps"]) == tuple(r["step"] for r in rows) == STEPS
            and (cfg["panels"], cfg["practice"]) == pins()
            and cfg["order"] == digest(batches(seed, "staged", 12288))
            and cfg["initial"] == rows[0]["model"] and cfg["restart"]["split"] == 1
            and cfg["restart"]["step"] == 2 and cfg["restart"]["model"] != cfg["initial"], "Wrong history")
    archive = run["archive"]
    require(365000000 < archive["size"] < 400000000 and archive["sha256"] == run["sha256"]
            and len(bytes.fromhex(run["sha256"])) == 32 and archive["seconds"] > 0
            and run["peak"] > 0 and run["setup_s"] > 0 and run["split_s"] > 0 and run["save_s"] > 0,
            "Invalid costs or archive")
    previous = {}
    for i, row in enumerate(rows):
        require(set(row["scores"]) == set(SIZES) and len(bytes.fromhex(row["model"])) == 32
                and row["probe_s"] > 0 and 0 <= row["train_s"] < row["elapsed"] <= run["elapsed"]
                and (row["interval"] is None if not i else
                     len(row["interval"]) == (7 if cfg["arch"] == "packet" else 11)
                     and all(map(isfinite, row["interval"]))
                     and row["train_s"] > rows[i-1]["train_s"] and row["elapsed"] > rows[i-1]["elapsed"]),
                "Probe drift")
        for split, panel in row["scores"].items():
            n = SIZES[split]
            final = row["step"] == STEPS[-1]
            require(set(panel) == ({"fields", "native", "selection", "reuse"} if final else {"fields"})
                    and set(panel["fields"]) == ({"26", "29", "30"} if final else {"26"}), "Wrong panel")
            for cell in panel["fields"].values():
                check_cell(cell, n, True)
            value = panel["fields"]["26"]
            now = value["membership"]["strict"]
            if i:
                change = value["change"]
                require(0 <= change["retained"] <= min(now, previous[split]) and
                        change["retained"]+change["lost"] == previous[split] and
                        change["retained"]+change["gained"] == now, "Broken retention")
            previous[split] = now
            if final:
                check_boundary(panel, split)
    return run


def reduce(folder, archive, *, value_groups=None):
    """Check each saved reading once. Optional flags stay in memory for paired audits."""
    run = json.loads((folder/"run.json").read_bytes())
    pin, size, seconds = archive.read_text().split()
    run["archive"] = dict(sha256=pin, size=int(size), seconds=float(seconds))
    masks = {}
    for row in run["rows"]:
        require(row == json.loads((folder/f'step-{row["step"]}.json').read_bytes()), "Changed step")
        if value_groups is not None and row["step"] in (STEPS[0], *STEPS[-2:]):
            require(row["step"] not in value_groups, "Repeated membership")
            value_groups[row["step"]] = {k: tuple(v["fields"]["26"]["groups"]) for k, v in row["scores"].items()}
        aggregates(row["scores"], masks)
    return verify(run)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--archive", type=Path)
    args = p.parse_args()
    if bool(args.source) != bool(args.archive):
        p.error("Supply both the run directory and archive receipt")
    if args.source:
        result = reduce(args.source, args.archive)
        with args.report.open("x") as f:
            print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=f)
    result = verify(json.loads(args.report.read_bytes()))
    print(file_sha256(args.report), result["design"]["seed"])
    for row in result["rows"]:
        print(row["step"], [(k, v["fields"]["26"]["stages"][-1]["exact"],
                             v["fields"]["26"]["membership"]["strict"]) for k, v in row["scores"].items()])


if __name__ == "__main__":
    main()
