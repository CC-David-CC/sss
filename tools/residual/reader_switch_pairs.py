"""Separate correct paired paths from matching response behavior in the switch replay."""

import argparse
from hashlib import sha256
import json
import sys

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import SEEDS
from sss.suites.ascii_school.reader_switch_early import ARMS, OFFSETS, SPLITS, endpoints
from .reader_key_verify import EDITS, PROGRAMS
from .reader_substeps_lag_loss import csv_bytes
from .reader_switch_early import N, ROOT, verify


PINS = {
    7612: "64c1d43ad4006f2310cb4e47ebdc4ee517971fbb6bbc86fa71e39bc0113545f8",
    7613: "5db6337cdcea6fe13739d24cdaf43bf7c2858258665b97cfeaf7c9ecef227ca8",
    7614: "b9080cb4079c565175fe67fa211539a07dc6b58ba2332ee74b9084099a689813",
}
CHANGED = ("key", "first", "second")


def partition(name, edit, n=N):
    """Only compare emitted finals when both first calls admitted a second call."""
    require(name in EDITS, "Unknown edit")
    accepted, flips, both, paths = (edit[k] for k in ("accepted", "accepted_flips", "both", "path_both"))
    require(all(type(x) is int and 0 <= x <= n for x in (accepted, flips, both, paths, edit["flips"]))
            and 0 <= edit["flips"]-flips <= n-accepted, "Invalid flip counts")
    expected = flips if name in CHANGED else accepted-flips
    bins = dict(paths=paths, finals_only=both-paths, behavior_only=expected-both,
                opposite=accepted-expected, rejected=n-accepted)
    require(min(bins.values()) >= 0 and sum(bins.values()) == n, "Impossible accepted pairs")
    return bins


def paired(programs, program, mode):
    """Check edited marginals against the other programs on the same tables."""
    a, b = program
    other = {"A": "B", "B": "A"}
    target = dict(key=program, first=other[a]+b, alternative=other[a]+b, second=a+other[b])
    arms = {p: programs[p]["arms"][mode] for p in PROGRAMS}
    r = arms[program]
    # Every edit except row order permutes a complete original census. In
    # particular the other first operation is bijective on the twelve keys.
    reordered = r["common"]["exact"]-r["exact"]-sum(arms[p]["exact"] for p in target.values())
    require(0 <= reordered <= N, "Impossible reordered total")
    edits = r["edits"]
    for single, pair, strict in (("exact", "both", "strict"), ("both", "path_both", "path_strict")):
        # Intersection of the five pair events within successes on the original.
        totals = [e[pair] for e in edits.values()]
        require(max(0, sum(totals)-4*r[single]) <= r[strict] <= min(totals), "Impossible strict count")
    for name in EDITS:
        e = edits[name]
        marginal = reordered if name == "order" else arms[target[name]]["exact"]
        require(max(0, r["exact"]+marginal-N) <= e["both"] <= min(r["exact"], marginal),
                "Incompatible final overlap")
        if name != "order":
            peer = arms[target[name]]
            for single, pair in (("valid", "accepted"), ("both", "path_both")):
                require(max(0, r[single]+peer[single]-N) <= e[pair] <= min(r[single], peer[single]),
                        "Incompatible path or acceptance overlap")
            if name != "key":
                require(e == peer["edits"][name], "Different reciprocal edit")
            if name == "second":
                require(e["accepted"] == r["valid"], "Second instruction changed admission")
        yield dict(program=program, arm=mode, edit=name, n=N, original=r["both"], strict=r["path_strict"],
                   original_final=r["exact"], edited_final=marginal, accepted_flips=e["accepted_flips"],
                   **partition(name, e))


def study():
    rows = []
    for seed in SEEDS:
        parent, child, _ = endpoints(ROOT, seed)
        source = (ROOT/f"switch-early-{seed}.json").read_bytes()
        require(sha256(source).hexdigest() == PINS[seed], "Different switch report")
        report = verify(json.loads(source), parent, child)
        for point in report["rows"]:
            for split in SPLITS:
                programs = point["scores"][split]["programs"]
                for program in PROGRAMS:
                    for mode in ARMS:
                        rows.extend(dict(seed=seed, panel=split, offset=point["offset"], **row)
                                    for row in paired(programs, program, mode))
    require(len(rows) == len(SEEDS)*len(SPLITS)*len(OFFSETS)*len(PROGRAMS)*len(ARMS)*len(EDITS),
            "Incomplete pairs")
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--all", action="store_true", help="Include every program, caller and reading")
    args = cli.parse_args()
    rows = study()
    if not args.all:
        rows = [r for r in rows if r["program"] == "BA" and r["arm"] == "self_full" and r["offset"] in (8, 32)]
    sys.stdout.buffer.write(csv_bytes(rows))
