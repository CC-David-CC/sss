"""Verify one practice-order block and strip private hits before publication."""

import argparse
import json
from pathlib import Path
import re

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_compose import OMIT
from sss.suites.ascii_school.reader_substeps import READINGS, batches
from sss.suites.ascii_school.reader_substeps_extension import PARENTS
from sss.suites.ascii_school.reader_substeps_order import ENDS, INITIAL, block_plan, parent
from .reader_substeps import SIZES, aggregates, pins, require
from .reader_substeps_compare import check_panels, composition, interval, practice_pin, read


REFERENCE_MODELS = {
    7612: "da5d20acbb3f590a75797039c2b5c7545a7d886052b4bf8386aca6b5502c4176",
    7613: "9fc251ca4b623bc74f94c1f7fc9e317cd696b476be144844803f946431bd50d6",
    7614: "79d8398454e87a1038e3c6d38af63ff170bbc76383c8fa64f7bcb5be191dff60",
}


def pin(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def reference_rng(ref, stream):
    """Require the frozen reference replay for this stream, including common-order prefixes."""
    require(ref["seed"] == ref["stream"] == stream and ref["phase"] == 0 and ref["step"] == ENDS[-1]
            and ref["checkpoint"] == PARENTS[stream] and ref["panels"] == pins()[0]
            and ref["order"] == digest(batches(stream, "staged", ENDS[-1]))
            and ref["model"] == REFERENCE_MODELS[stream] and pin(ref["native"])
            and len(ref["rng"]) == 2 and all(map(pin, ref["rng"])), "Wrong replay reference")
    return ref["rng"]


def check_design(cfg, prior, ref):
    block = tuple(cfg["block"])
    expected = parent(*block)
    end = block[-1]
    plan = block_plan(*block)
    start = end-12288
    steps = [s for s in READINGS if start < s <= end or s == start == 0]
    return _check_schedule(cfg, prior, ref, expected, plan, steps)


def _check_schedule(cfg, prior, ref, expected, plan, steps):
    block = tuple(cfg["block"])
    init, stream, phase, end = block
    start = end-12288
    require((cfg["schedule"], cfg["arch"], cfg["device"], cfg["torch"], cfg["parameters"]) ==
            ("order", "packet", "cuda", "2.14.0+cu132", 30451712) and not cfg["mini"]
            and cfg["recompute"] == [1, 2, 3, 5] and cfg["tokens"] == 800*12288
            and (cfg["seed"], cfg["stream"], cfg["phase"]) == block[:3]
            and cfg["initial"] == INITIAL[init] and cfg["rng"] == reference_rng(ref, stream)
            and cfg["task"] == plan[start][0] and (cfg["start"], cfg["steps"]) == (start, steps)
            and cfg["order"] == digest(plan) and (cfg["panels"], cfg["practice"]) == pins()
            and cfg["fields"] == practice_pin() and cfg["composition"] == composition()
            and cfg["omitted"] == list(OMIT), "Different order experiment")
    proof = cfg["restart"]
    require(proof["split"] == start+1 and proof["step"] == start+2 and pin(proof["model"])
            and proof["model"] != cfg.get("boundary", cfg["initial"]), "Bad restart")
    require((expected is None) == (prior is None), "Wrong predecessor presence")
    if prior is None:
        require("parent" not in cfg and "boundary" not in cfg, "Unexpected parent")
    else:
        old, row = prior["design"], prior["rows"][-1]
        require(cfg["parent"] == prior["sha256"] and cfg["boundary"] == row["model"]
                and row["step"] == start and old["order"] == digest(plan[:start])
                and all(old[k] == cfg[k] for k in ("initial", "seed", "arch", "torch", "device", "fields",
                                                   "parameters", "practice", "panels", "mini", "recompute")),
                "Broken order history")
        if isinstance(expected, str):
            require(old["schedule"] == "staged" and prior["sha256"] == expected, "Wrong field parent")
        else:
            require(old["schedule"] == "order" and old["block"] == list(expected)
                    and old["rng"] == cfg["rng"], "Wrong phase parent")
    return plan


def strip_hits(row):
    """Keep a commitment to replayable originals without exporting per-question data."""
    hits = row.pop("originals")
    require(set(hits) == set(SIZES), "Wrong original panels")
    for panel, n in SIZES.items():
        cells = row["scores"][panel]["native"]["cells"]
        require(set(hits[panel]) == {"familiar", "omitted"}, "Missing originals")
        for name, size in (("familiar", 3*n//2), ("omitted", n//2)):
            values = hits[panel][name]
            require(len(values) == len(cells[name]["groups"]) == size and
                    all(type(v) is int and strict <= v <= 1
                        for v, strict in zip(values, cells[name]["groups"], strict=True)) and
                    sum(values) == cells[name]["stages"][-1]["exact"], "Wrong original hits")
    row["originals_sha256"] = digest(hits)


def check_initial(run):
    # The runner times the empty update loop too. Keep its measured overhead.
    row = run["rows"][0]
    require(run["restore_s"] == run["boundary_s"] == 0
            and row["step"] == 0 and row["interval"] == {}
            and row["model"] == run["design"]["initial"]
            and 0 <= row["train_s"]
            and run["setup_s"] + run["split_s"] + row["train_s"] + row["probe_s"] <= row["elapsed"],
            "Wrong fresh start")


def verify(run, prior, ref):
    return _verify(run, prior, check_design(run["design"], prior, ref))


def _verify(run, prior, plan):
    cfg, receipt = run["design"], run["archive"]
    require(pin(receipt["run_sha256"]) and pin(run["sha256"]) and run["sha256"] == receipt["sha256"] != cfg.get("parent")
            and 365000000 < receipt["size"] < 400000000 and receipt["seconds"] > 0
            and all(run[k] > 0 for k in ("setup_s", "split_s", "save_s", "peak")), "Invalid receipt")
    if prior is None:
        check_initial(run)
    else:
        require(run["restore_s"] > 0 and run["boundary_s"] > 0, "Missing parent replay")
    previous = boundary = prior["rows"][-1]["scores"] if prior else None
    cursor, trained, elapsed = cfg["start"], 0., 0.
    for step, row in zip(cfg["steps"], run["rows"], strict=True):
        require(step == row["step"] and pin(row["model"]) and row["probe_s"] > 0
                and (step == 0 or row["train_s"] > trained)
                and 0 <= row["train_s"] < row["elapsed"] <= run["elapsed"]
                and row["elapsed"]-elapsed >= row["train_s"]-trained, "Bad reading")
        if step == ENDS[-1]:
            require(pin(row["originals_sha256"]) and 0 < row["pair_s"] < row["elapsed"], "Bad replay")
        else:
            require("originals_sha256" not in row and "pair_s" not in row, "Unexpected replay")
        interval(row, plan, cursor, "packet")
        check_panels(row["scores"], previous, boundary, step == len(plan))
        previous = row["scores"]
        cursor, trained, elapsed = step, row["train_s"], row["elapsed"]
    raw = json.dumps(run, separators=(",", ":"), allow_nan=False)
    require(not any(s in raw for s in ('"groups":', '"originals":', '"hits":', '"outputs":', '/mnt/', '/home/')),
            "Private data in aggregate")
    return run


def reduce(source, archive, earlier, ref):
    run, prior = _read_block(source, archive, earlier)
    return verify(run, prior, ref)


def _read_block(source, archive, earlier):
    run = read(source)
    sha, size, seconds = archive.read_text().split()
    run["archive"] = dict(sha256=sha, size=int(size), seconds=float(seconds),
                          run_sha256=file_sha256(source/"run.json"))
    masks = {}
    prior = read(earlier) if earlier else None
    if prior:
        aggregates(prior["rows"][-1]["scores"], masks)
    for row in run["rows"]:
        if row["step"] == ENDS[-1]:
            strip_hits(row)
        aggregates(row["scores"], masks)
    return run, prior


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("report", type=Path)
    cli.add_argument("reference", type=Path)
    cli.add_argument("--parent", type=Path)
    cli.add_argument("--source", type=Path)
    cli.add_argument("--archive", type=Path)
    args = cli.parse_args()
    ref = json.loads(args.reference.read_bytes())
    if bool(args.source) != bool(args.archive):
        cli.error("Supply source and archive together")
    if args.source:
        result = reduce(args.source, args.archive, args.parent, ref)
        with args.report.open("x") as f:
            print(json.dumps(result, separators=(",", ":"), allow_nan=False), file=f)
    else:
        prior = json.loads(args.parent.read_bytes()) if args.parent else None
        result = verify(json.loads(args.report.read_bytes()), prior, ref)
    print(file_sha256(args.report), result["design"]["block"])
