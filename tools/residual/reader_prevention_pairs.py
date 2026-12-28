"""Diagnose edited two-call paths from PREVENTION aggregates alone."""

import argparse
from hashlib import sha256
from itertools import product
import json
import sys

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_prevention import ARMS, OFFSETS, SPLITS
from sss.suites.ascii_school.reader_substeps import SEEDS
from sss.suites.ascii_school.reader_switch_early import ARMS as CALLERS
from .reader_key_verify import EDITS, PROGRAMS
from .reader_prevention import ROOT, verify
from .reader_substeps_lag_loss import csv_bytes
from .reader_switch_pairs import N, paired

PINS = {
    7612: "10fd12c7cc2d69cb7fd2162681a5224d3f63569cae1439381b98c6b9d1ed433a",
    7613: "2beffb7b4200d62c40e55ef01c492d03348b5b7326fb47c996b0c683f3d65336",
    7614: "2dc9a65588f110fdb32ebf4988a2050656614ebe98c7cb06f00718111942b79f",
}


def stages(free, restricted, supplied):
    """Partition successes on both views, including both stops.

    A correct free key is also the first maximum among keys. The probe
    checks that an unchanged key generates the same stop. A successful
    restricted path already calls the second reader at the true key.
    Each inclusion holds per view and thus for their intersection.
    """
    require(all(type(v) is int for v in (free, restricted, supplied))
            and 0 <= free <= restricted <= supplied <= N, "Non-nested path counts")
    return dict(paths=free, restriction_gain=restricted-free,
                supply_only=supplied-restricted, still_failed=N-supplied)


def breakdown(programs, program):
    """Keep the free caller's failure modes separate from assisted scores."""
    records = {caller: {r["edit"]: r for r in paired(programs, program, caller)}
               for caller in CALLERS}
    for edit in EDITS:
        free, keys, right, wrong, value, toggle = (
            records[c][edit] for c in ("self_full", "self_keys", "true", "swap", "value", "toggled"))
        bins = stages(free["paths"], keys["paths"], right["paths"])
        for outcome in ("original", "strict", "paths"):
            require(free[outcome] <= keys[outcome] <= right[outcome], "Non-nested caller scores")
            require(wrong[outcome] == 0 and max(toggle[outcome], value[outcome]) <= right[outcome],
                    "Incompatible caller controls")
        require(not right["rejected"] and not wrong["rejected"] and not right["finals_only"],
                "Supplied keys must be accepted")
        if edit == "alternative":
            for control in (right, wrong):
                require(control["paths"]+control["finals_only"] == control["original_final"]
                        and control["accepted_flips"] == 0, "Changed shared second request")
        lost = free["original"]-free["paths"]
        require(0 <= lost <= free["original"]-free["strict"], "Invalid paired loss")
        yield dict(program=program, edit=edit, n=N, original=free["original"],
                   strict=free["strict"], lost=lost, **bins,
                   **{k: free[k] for k in ("accepted_flips", "finals_only", "behavior_only",
                                           "opposite", "rejected")},
                   wrong_finals=wrong["finals_only"], value_paths=value["paths"],
                   toggled_paths=toggle["paths"])


def reduce_pairs(reports):
    require(set(reports) == set(SEEDS), "Missing seed")
    rows = []
    for seed in SEEDS:
        record = reports[seed]
        require(seed == record["seed"] and set(record["arms"]) == set(ARMS), "Wrong reader or arm")
        for arm in ARMS:
            for t, point in zip(OFFSETS, record["arms"][arm]["rows"], strict=True):
                require(t == point["offset"], "Wrong reading")
                for panel, program in product(SPLITS, PROGRAMS):
                    for r in breakdown(point["scores"][panel]["programs"], program):
                        rows.append(dict(seed=seed, arm=arm, offset=t, panel=panel, **r))
    return rows


def study():
    reports = {}
    for seed in SEEDS:
        raw = (ROOT/f"prevention-{seed}.json").read_bytes()
        require(sha256(raw).hexdigest() == PINS[seed], "Different prevention report")
        reports[seed] = verify(json.loads(raw))
    return reduce_pairs(reports)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--all", action="store_true", help="Show every reading and program")
    args = cli.parse_args()
    rows = study()
    if not args.all:
        rows = [r for r in rows if r["program"] == "BA" and r["offset"] in (32, 64, 128)]
    sys.stdout.buffer.write(csv_bytes(rows))
