"""Aggregate only verified, matched position and six-way training runs."""

import json
import sys
from pathlib import Path

import torch

from sss.suites.ascii_school.attention import BATCH, LAYER, RATE, STEPS, WEIGHT
from sss.suites.ascii_school.displacement import LATE
from sss.suites.ascii_school.head_report import check_counts, summary
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_head_screen import PIN, corpus

from .head_receipt import verify_run
from .head_selectivity import ROW_REFERENCE, ROW_STUDY


def check(config, seed, arm):
    fields = {
        "seed": seed,
        "arm": arm,
        "revision": ROW_REFERENCE,
        "layer": LAYER,
        "rate": RATE,
        "weight": WEIGHT,
        "steps": STEPS,
        "batch": BATCH,
        "depth": 1,
        "parent": LATE[seed],
        "bank": PIN,
    }
    require(all(config[k] == v for k, v in fields.items()), "Study mismatch")


def report(bank, root, observations):
    records = read(observations)
    replay = {(r["seed"], r["arm"]): r for r in records}
    require(
        len(records) == len(replay) == len(LATE) * len(ROW_STUDY), "Incomplete replay"
    )
    data = corpus(bank)
    hardware = set()
    result = []
    for seed in LATE:
        base = None
        for arm in ROW_STUDY:
            cfg, hist, pin = verify_run(root, seed, arm, data)
            check(cfg, seed, arm)
            hardware.add((cfg["hardware"], cfg["torch"]))
            match = [
                sorted(hist[0]["passed"]),
                sorted(hist[0]["fresh_ids"]),
                cfg["lessons"],
                [r["fresh_digest"] for r in hist],
                [r["training"]["tokens"] for r in hist[1:]],
            ]
            if base is None:
                base = match
            require(match == base, "Different starting answers, masks or exposures")
            rows = []
            for i, r in enumerate(hist):
                check_counts(r, hist[max(0, i - 1)])
                rows.append(summary(r, hist[0], i, 1))
            observed = replay[seed, arm]
            require(
                observed["candidate"] == hist[-1]["training"]["candidate_sha256"]
                and len(observed["passes"]) == 1,
                "Wrong replay",
            )
            value = observed["passes"][0]["value"]
            require(
                abs(value["correct"][2] - rows[-1]["heads"]["value_mass"][0][2]) < 1e-5,
                "Attention mismatch",
            )
            result.append(
                {
                    "config": cfg,
                    "checkpoint": pin,
                    "rounds": rows,
                    "replay": observed["passes"][0],
                }
            )
    require(len(hardware) == 1, "Different hardware")
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    bank, root, observations, out = map(Path, sys.argv[1:])
    payload = json.dumps(report(bank, root, observations), allow_nan=False, indent=2)
    with out.open("x") as f:
        f.write(payload + "\n")
