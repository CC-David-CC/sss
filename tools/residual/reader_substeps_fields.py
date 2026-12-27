"""Audit field practice and join successes to the preceding single-read endpoint."""

import argparse
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import FIELDS, READINGS, batches, field, panels
from .reader_substeps import SIZES, aggregates, check_boundary, check_cell, require, verify as verify_parent

STEPS = tuple(s for s in READINGS if 12288 < s <= 24576)
ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/substeps"
PINS = {7612: "cb371b2edb975b82f64ff1ea051c90a9ae5ce20e949384a802e8c42d94ca5330",
        7613: "463d203e9bbe7eabcd2a2b3e8969fdd184a3198744adb20a02a3cafa89864c23",
        7614: "98974f98b3110b3b4ba0bc74dd48ad06935d553ce06db92e9959f73a65398f9f"}


@lru_cache(maxsize=1)
def practice_pin():
    cases = training(panels(), True)
    pairs = [field(case, prompt) for prompt in FIELDS for case in cases]
    return digest(list(zip(*pairs, strict=True)))


def parent(seed):
    path = ROOT/f"public-{seed}-packet-staged.json"
    require(file_sha256(path) == PINS[seed], "Parent aggregate changed")
    return verify_parent(json.loads(path.read_bytes()))


def changes(old, new):
    """Only readings of the same panel and task belong to an intersection."""
    before, after, delta = old["membership"], new["membership"], new["change"]
    require(set(delta) == {"retained", "lost", "gained"} and before["n"] == after["n"]
            and all(type(k) is int and k >= 0 for k in delta.values())
            and delta["retained"]+delta["lost"] == before["strict"]
            and delta["retained"]+delta["gained"] == after["strict"]
            and before["strict"]+delta["gained"] <= before["n"], "Broken intersection")


def verify(run, prior):
    old, cfg = prior["design"], run["design"]
    seed = old["seed"]
    require(cfg["arch"] in ("packet", "sequence") and old["schedule"] == "staged" and old["start"] == 0
            and cfg["start"] == prior["rows"][-1]["step"] == 12288 and cfg["parent"] == prior["sha256"]
            and cfg["boundary"] == prior["rows"][-1]["model"]
            and all(cfg[k] == old[k] for k in ("arch", "seed", "schedule", "parameters", "torch", "device",
                                               "initial", "panels", "practice", "recompute", "mini"))
            and cfg["fields"] == practice_pin() and cfg["order"] == digest(batches(seed, "staged", 24576))
            and cfg["tokens"] == 9830400 and tuple(cfg["steps"]) == STEPS
            and tuple(r["step"] for r in run["rows"]) == STEPS
            and (cfg["restart"]["split"], cfg["restart"]["step"]) == (12289, 12290)
            and len(bytes.fromhex(cfg["restart"]["model"])) == 32 and cfg["restart"]["model"] != cfg["boundary"],
            "Different task switch")
    receipt = run["archive"]
    require(receipt["sha256"] == run["sha256"] != cfg["parent"] and len(bytes.fromhex(run["sha256"])) == 32
            and 365000000 < receipt["size"] < 400000000 and receipt["seconds"] > 0
            and all(run[k] > 0 for k in ("setup_s", "restore_s", "boundary_s", "split_s", "peak", "save_s")),
            "Missing receipt")
    boundary = previous = prior["rows"][-1]["scores"]
    elapsed = trained = 0.
    for row in run["rows"]:
        require(set(row["scores"]) == set(SIZES) and len(bytes.fromhex(row["model"])) == 32
                and trained < row["train_s"] < row["elapsed"] <= run["elapsed"]
                and row["elapsed"]-elapsed >= row["train_s"]-trained and row["probe_s"] > 0
                and len(row["interval"]) == (7 if cfg["arch"] == "packet" else 11)
                and all(map(isfinite, row["interval"])), "Bad interval")
        elapsed, trained = row["elapsed"], row["train_s"]
        final = row["step"] == STEPS[-1]
        for split, panel in row["scores"].items():
            require(set(panel) == ({"fields", "native", "selection", "reuse"} if final else {"fields"}),
                    "Unregistered panel")
            require(set(panel["fields"]) == ({"26", "29", "30"} if final else {"26"}), "Field coverage")
            for key, cell in panel["fields"].items():
                check_cell(cell, SIZES[split], True)
                base = previous if key == "26" else boundary
                changes(base[split]["fields"][key], cell)
            if final:
                check_boundary(panel, split)
                for name, result in panel["selection"].items():
                    changes(boundary[split]["selection"][name], result)
                for name in ("omitted", "familiar"):
                    changes(boundary[split]["native"]["cells"][name], panel["native"]["cells"][name])
                    for key, modes in panel["reuse"].items():
                        for kind, results in modes.items():
                            changes(boundary[split]["reuse"][key][kind][name], results[name])
        previous = row["scores"]
    return run


def reduce(folder, archive, earlier):
    run = json.loads((folder/"run.json").read_bytes())
    pin, size, seconds = archive.read_text().split()
    run["archive"] = dict(sha256=pin, size=int(size), seconds=float(seconds))
    prior = json.loads((earlier/"run.json").read_bytes())
    require(prior["sha256"] == run["design"]["parent"], "Wrong private predecessor")
    masks = {}
    for data, base in ((prior, earlier), (run, folder)):
        for row in data["rows"]:
            require(row == json.loads((base/f'step-{row["step"]}.json').read_bytes()), "Reading changed")
            aggregates(row["scores"], masks)
    return run, prior


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--earlier", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--value-report", type=Path, help="Verified value aggregate for the sequence reader")
    a = p.parse_args()

    def previous(cfg):
        if cfg["arch"] == "packet":
            require(a.value_report is None, "Use the registered packet pins")
            return parent(cfg["seed"])
        require(a.value_report is not None, "Need sequence value report")
        report = verify_parent(json.loads(a.value_report.read_bytes()))
        baseline = parent(cfg["seed"])["design"]
        require(all(report["design"][k] == baseline[k] for k in
                    ("seed", "initial", "order", "practice", "parameters", "panels", "torch", "device")),
                "Different paired value run")
        return report

    if len({bool(a.source), bool(a.earlier), bool(a.archive)}) > 1:
        p.error("Give the source, earlier history and receipt together")
    if a.source:
        result, old = reduce(a.source, a.archive, a.earlier)
        public = previous(result["design"])
        require(old == {k: v for k, v in public.items() if k != "archive"}, "Previous scores changed")
        verify(result, public)
        with a.report.open("x") as out:
            print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=out)
    result = json.loads(a.report.read_bytes())
    verify(result, previous(result["design"]))
    print(file_sha256(a.report), result["design"]["seed"])


if __name__ == "__main__":
    main()
