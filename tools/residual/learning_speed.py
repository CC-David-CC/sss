"""Paired stage learning rates in fresh answers per recorded second."""

import itertools
import math
import sys
from pathlib import Path

from .stage_pairs import SEEDS, read, require, summarize, write


def rates(previous, current, end):
    require(end in (288, 304), "Invalid endpoint")
    for records, n in [(previous, end - 16), (current, end)]:
        list(summarize(records, n))
    prior = {(r["seed"], r["arm"]): r for r in previous}
    now = {(r["seed"], r["arm"]): r for r in current}
    for seed in SEEDS:
        for arm in ("stay", "jump", "ladder"):
            a, b = prior.get((seed, arm)), now.get((seed, arm))
            row = {
                "seed": seed,
                "arm": arm,
                "end": end,
                "status": "pending",
                "seconds": None,
                "previous_fresh": None,
                "fresh": None,
                "fresh_gain_per_second": None,
                "frozen_net": None,
                "lost": None,
                "gained": None,
            }
            if a and b:
                rows = a["rounds"] + b["rounds"]
                for p, q in itertools.pairwise(rows):
                    require(
                        0 < p["seconds"] < q["seconds"]
                        and math.isfinite(q["seconds"])
                        and q["tokens"] > p["tokens"]
                        and q["retained"] + q["lost"] == p["exact"],
                        "Broken trajectory",
                    )
                seconds = rows[-1]["seconds"] - rows[15]["seconds"]
                old, new = a["means"]["fresh"], b["means"]["fresh"]
                row.update(
                    status="measured",
                    seconds=seconds,
                    previous_fresh=old,
                    fresh=new,
                    fresh_gain_per_second=(new - old) / seconds,
                    frozen_net=rows[-1]["exact"] - rows[15]["exact"],
                    lost=sum(r["lost"] for r in b["rounds"]),
                    gained=sum(r["gained"] for r in b["rounds"]),
                )
            yield row


if __name__ == "__main__":
    end = int(sys.argv[1])
    before, after, dest = map(Path, sys.argv[2:])
    require(not dest.exists(), "New output only")

    def load(folder, n):
        return [read(p) for p in folder.glob(f"stage-*-{n}.json")]

    write(dest, list(rates(load(before, end - 16), load(after, end), end)))
