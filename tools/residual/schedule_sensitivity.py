"""Leave out whole seeds, keeping both related equality orders together."""

import csv
import sys
from pathlib import Path

from .replay_comparison import compare, index, require


def summarize(results, seeds):
    deltas = []
    for seed in seeds:
        for arm in "PS":
            start = results[seed, arm, 0]
            end = results[seed, arm, 48]
            deltas.append(
                (
                    int(end["frozen"]) - int(start["frozen"]),
                    float(end["elapsed"]),
                    int(end["lost"]),
                    int(end["fresh"]),
                )
            )
    net, seconds, lost, fresh = map(sum, zip(*deltas, strict=True))
    return net, seconds, net / seconds, lost, fresh


def sensitivity(root):
    require(len(list(compare(root, True))) == 6, "Unmatched inputs")
    mixed = index(root / "replay.csv")
    blocks = index(root / "blocked.csv")
    seeds = (4201, 4202, 4203)
    for omit in (None, *seeds):
        chosen = [s for s in seeds if s != omit]
        a, b = [summarize(x, chosen) for x in (mixed, blocks)]
        yield {
            "omit": omit or "none",
            "runs": len(chosen) * 2,
            "mixed_net": a[0],
            "blocked_net": b[0],
            "mixed_seconds": a[1],
            "blocked_seconds": b[1],
            "mixed_rate": a[2],
            "blocked_rate": b[2],
            "rate_difference": b[2] - a[2],
            "lost_difference": b[3] - a[3],
            "fresh_difference": b[4] - a[4],
        }


if __name__ == "__main__":
    rows = list(sensitivity(Path(sys.argv[1])))
    out = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
