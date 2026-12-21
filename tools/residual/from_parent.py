"""Cumulative progress from sealed Q1 parents, including transition damage."""

import sys
from pathlib import Path
from statistics import mean

from .learning_speed import rates
from .stage_pairs import DOC, SEEDS, read, require, summarize, write

# Cumulative seconds from assessment.row after root_proof on the sealed archive.
CLOCK = {4201: 1792.2243814145913, 4202: 1805.8802314200439, 4203: 1567.44640372484}


def cumulative(stages):
    require(1 <= len(stages) <= 3, "Expected one to three stages")
    list(summarize(stages[0], 272))
    for i in range(1, len(stages)):
        list(rates(stages[i - 1], stages[i], 272 + 16 * i))
    index = [{(r["seed"], r["arm"]): r for r in stage} for stage in stages]
    for seed in SEEDS:
        parent = read(DOC.parent / f"long-inputs/q1-sum4-{seed}-256.json")
        history = [
            dict(zip(parent["columns"], v, strict=True))
            for v in parent["observations"][-16:]
        ]
        require([v["round"] for v in history] == list(range(241, 257)), "Parent window")
        base = mean(r["fresh"] for r in history)
        last = history[-1]
        for arm in ("stay", "jump", "ladder"):
            path = [stage.get((seed, arm)) for stage in index]
            (replay,) = [
                r["before"]
                for r in read(DOC / f"rate-{arm}-v1.json")["runs"]
                if r["seed"] == seed and r["treatment"] == f"{arm}-quarter-q4"
            ]
            require(replay["candidate"] == parent["proof"]["endpoint"], "Wrong replay")
            row = {
                "seed": seed,
                "arm": arm,
                "end": 256 + 16 * len(path),
                "parent_fresh": base,
                "historical_exact": last["exact"],
                "replayed_exact": replay["exact"],
                "replayed_fresh": replay["fresh"],
                "replay_gain_per_second": None,
                "missing": " ".join(
                    str(272 + 16 * i) for i, r in enumerate(path) if not r
                ),
                "seconds": None,
                "fresh": None,
                "per_second": None,
                "frozen_net": None,
                "worst_frozen_delta": None,
            }
            if all(path):
                rows = [r for a in path for r in a["rounds"]]
                first = rows[0]
                require(
                    path[0]["config"]["parent"] == parent["proof"]["checkpoint"]
                    and first["retained"] + first["lost"] == replay["exact"]
                    and first["tokens"] > last["tokens"]
                    and first["seconds"] > CLOCK[seed],
                    "Wrong parent boundary",
                )
                seconds = rows[-1]["seconds"] - CLOCK[seed]
                fresh = path[-1]["means"]["fresh"]
                row.update(
                    seconds=seconds,
                    fresh=fresh,
                    per_second=(fresh - base) / seconds,
                    replay_gain_per_second=(fresh - replay["fresh"]) / seconds,
                    frozen_net=rows[-1]["exact"] - replay["exact"],
                    worst_frozen_delta=min(r["exact"] for r in rows) - replay["exact"],
                )
            yield row


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    require(not dest.exists(), "New output only")
    write(
        dest,
        list(
            cumulative(
                [
                    [read(p) for p in Path(folder).glob(f"stage-*-{272 + 16 * i}.json")]
                    for i, folder in enumerate(sys.argv[2:])
                ]
            )
        ),
    )
