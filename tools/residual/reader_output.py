"""Verify a four-cell same-seed output comparison against frozen measurements."""

import argparse
import json
from math import isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_output import (
    CELLS, PLAN, SPLITS, diagonal, references, require, same_rows,
)
from .reader_key_verify import N, fields
from .reader_switch_early import ROOT, panel


def verify(report, root=ROOT):
    fields(report, ("plan", "seed", "panels", "torch", "parameters", "sources", "cells",
                    "setup_s", "restore_s", "verify_s", "elapsed", "peak"))
    sources, frozen = references(root, report["seed"])
    require(report["plan"] == PLAN and all(
        report[k] == src["design"][k] for src in sources.values() for k in ("panels", "torch", "parameters")),
        "Changed experiment")
    pins, cells = report["sources"], report["cells"]
    fields(pins, ("P", "C"))
    fields(cells, CELLS)
    for label, src in sources.items():
        pin = pins[label]
        fields(pin, ("step", "checkpoint", "model", "readout"))
        require(pin["checkpoint"] == src["sha256"] and pin["model"] == src["rows"][-1]["model"]
                and pin["step"] == src["rows"][-1]["step"]
                and re.fullmatch("[0-9a-f]{64}", pin["readout"]), "Wrong output source")
    times = [report[k] for k in ("setup_s", "restore_s", "verify_s")]
    for name in CELLS:
        cell = cells[name]
        fields(cell, ("body", "readout", "seconds", "scores"))
        body, output = name
        require(cell["body"] == pins[body]["model"] and cell["readout"] == pins[output]["readout"],
                "Wrong output pairing")
        times.append(cell["seconds"])
        scores = cell["scores"]
        fields(scores, SPLITS)
        baseline = None if body == output else cells[body*2]["scores"]
        for split in SPLITS:
            panel(scores[split], split, None if baseline is None else baseline[split], n=N)
        if baseline is None:
            diagonal(scores, frozen[body])
        else:
            same_rows(scores, baseline)
    require(all(type(t) in (int, float) and isfinite(t) and t > 0 for t in times)
            and sum(times) <= report["elapsed"] <= 720
            and type(report["peak"]) is int and report["peak"] > 0, "Wrong clock or allocation")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report", type=Path)
    checked = verify(json.loads(cli.parse_args().report.read_bytes()))
    print("Verified", checked["seed"], *CELLS)
