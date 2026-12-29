"""Validate one frozen RELABEL aggregate against its archived SWITCH reader."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import SEEDS, panels, topology
from sss.suites.ascii_school.reader_substeps_field_switch import END, FORKS, PINS, STRIDE, plan
from .reader_relabel import check_reference, exchange, reconcile, sizes
from .reader_substeps_fields import ROOT

SOURCES = {
    24576: "93cc8118755dfb5f7a7695018915ad70c7b4a0f24d68623277500937c02596a9",
    49152: "620c9f3a2f6ad594136cf061e37a4e7d4eead1ad0f7870d1ad13efdb6e80dfa9",
}
PROTOCOL = "098e7d5f14ff29f515086911c83a260305e642550af137f86f8ece8e55ddd68d"
SPLITS = ("validation", "fresh")
CLOCKS = ("setup", "restore", *SPLITS, "integrity")
STACK = dict(torch="2.7.1+cu118", device="cuda", precision="fp32", deterministic=True,
             batch=32, requests_per_panel=4608, forward_batches=1152)


def reference(switch, seed, root=ROOT):
    require(type(switch) is int and switch in FORKS and type(seed) is int and seed in SEEDS,
            "Unexpected reader or fork")
    require(sha256((root.parents[1]/"SUBSTEPS-RELABEL.md").read_bytes()).hexdigest() == PROTOCOL,
            "Changed protocol")
    raw = (root/f"switch-{switch}-{END}.jsonl").read_bytes()
    require(sha256(raw).hexdigest() == SOURCES[switch], "Different SWITCH file")
    run = json.loads(raw.splitlines()[SEEDS.index(seed)])
    design, archive = run["design"], run["archive"]
    data = panels()
    require(design["seed"] == seed and design["fork"] == switch and design["schedule"] == "p4_compose"
            and design["field_parent"] == PINS[switch][seed] and design["steps"] == [END]
            and design["start"] == END-STRIDE and design["parameters"] == 30451712
            and design["arch"] == "packet" and design["cell"] == "packet_route" and not design["mini"]
            and design["panels"] == digest(data) and design["omitted"] == list(OMIT)
            and design["order"] == digest(plan(seed, switch)) and design["objective"] == "both"
            and design["composition"] == digest([r.inputs() for r in training(data, False, OMIT)])
            and design["torch"] == STACK["torch"] and design["device"] == STACK["device"]
            and archive["sha256"] == run["sha256"] and run["rows"][-1]["step"] == END
            and archive["aggregate"] == digest({k: v for k, v in run.items() if k != "archive"}),
            "Mismatched archived reader")
    seen = {topology(t) for rows, _ in data["practice"] for t in (rows, exchange(rows))}
    for p in SPLITS:
        require(len(data[p]) == 48, "Wrong census")
        for rows, _ in data[p]:
            for table in (rows, exchange(rows)):
                key = topology(table)
                require(key not in seen, "Reused development table")
                seen.add(key)
    return run, {p: data[p] for p in SPLITS}


def metadata(run):
    cfg = run["design"]
    return dict(switch=cfg["fork"], seed=cfg["seed"], step=END, source=SOURCES[cfg["fork"]],
                sha256=run["sha256"], size=run["archive"]["size"], model=run["rows"][-1]["model"],
                panels=cfg["panels"], stack=STACK.copy())


def check(record, run, data):
    pins = metadata(run)
    require(set(record) == {*pins, "timing", "elapsed", "peak", "scores"}
            and digest({k: record[k] for k in pins}) == digest(pins), "Changed identity or stack")
    t = record["timing"]
    require(set(t) == set(CLOCKS) and all(type(v) in (int, float) and isfinite(v) and v > 0
            for v in (*t.values(), record["elapsed"])) and sum(t.values()) <= record["elapsed"]+1e-6
            and type(record["peak"]) is int and record["peak"] > 0, "Invalid costs")
    require(set(record["scores"]) == set(SPLITS), "Wrong panels")
    for p in SPLITS:
        result = reconcile(record["scores"][p], sizes(data[p]))
        check_reference(result, run["rows"][-1]["scores"][p]["native"])
    return record


def verify(record, root=ROOT):
    return check(record, *reference(record["switch"], record["seed"], root))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    args = cli.parse_args()
    result = verify(json.loads(args.file.read_bytes()))
    print(result["switch"], result["seed"], result["step"], result["model"], result["elapsed"])
