"""Compare the saved two-call path intersections with native BA retention."""

import argparse
from typing import NamedTuple

from .reader_substeps import require
from .reader_substeps_curricula import ARCHES, CONTROLS, SEEDS, cohort, linked, table
from .reader_substeps_fields import changes
from .reader_substeps_trajectories import retained

PANELS = ("validation", "fresh")
N = 576


class Counts(NamedTuple):
    prior: int
    now: int
    kept: int
    lost: int
    new: int
    native_kept: int
    first: int
    both: int
    final_only: int
    shifted: int
    start: int


def path(panel, prompt):
    """Count a group only if both calls were correct on all six views."""
    return panel["reuse"][prompt]["free"]["omitted"]


def interval(before, after, prompt):
    """Both checkpoints refer to the same BA requests. No per-item outputs required."""
    previous, current = path(before, prompt), path(after, prompt)
    native = after["native"]["cells"]["omitted"]
    changes(previous, current)
    changes(before["native"]["cells"]["omitted"], native)
    require(current["membership"]["n"] == native["membership"]["n"] == N,
            "Wrong BA denominator")
    modes = after["reuse"][prompt]
    wrong = [modes[k]["omitted"] for k in ("shift", "original")]
    require(all((r["valid"], r["first"]) == (current["valid"], current["first"]) for r in wrong),
            "The control changed the first call")
    delta = current["change"]
    return Counts(previous["membership"]["strict"], current["membership"]["strict"],
                  delta["retained"], delta["lost"], delta["gained"], native["change"]["retained"],
                  current["first"], current["both"], current["exact"]-current["both"],
                  *(r["exact"] for r in wrong))


def report(arch, control, staged, other):
    require(arch in ARCHES and control in CONTROLS and tuple(staged) == tuple(other) == SEEDS,
            "Incomplete cohort")
    rows = []
    for seed in SEEDS:
        for left, right in zip(staged[seed], other[seed], strict=True):
            linked(left, right)
        for schedule, blocks in (("staged", staged[seed]), (control, other[seed])):
            readings = []
            for end, block in zip((36864, 49152), blocks[-2:], strict=True):
                d, row = block["design"], block["rows"][-1]
                require((d["seed"], d["arch"], d["schedule"], row["step"]) ==
                        (seed, arch, schedule, end), "Wrong schedule or boundary")
                readings.append(row["scores"])
            for prompt in ("26", "30"):
                entries = [interval(readings[0][p], readings[1][p], prompt) for p in PANELS]
                gate = all(10*entry.kept >= 9*N for entry in entries)
                rows.append((seed, schedule, prompt, entries[0].kept, *entries[1], gate,
                             retained(readings[1], "omitted")))
    return table("Seed|Schedule|First prompt|Replay kept|Prior|Now|Kept|Lost|New|Native kept|"
                 "First|Both|Final only|Shift|Start|Path gate|Native gate", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arch", choices=ARCHES)
    parser.add_argument("control", choices=CONTROLS)
    args = parser.parse_args()
    print(report(args.arch, args.control, cohort(args.arch, "staged"), cohort(args.arch, args.control)))
