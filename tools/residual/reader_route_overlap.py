"""Bound individual BA improvements over both controls using saved paired counts."""

import argparse
import json
from pathlib import Path
import sys

from .reader_route_exchange import PANELS, STEPS, blocks, effects, require, schedule, verified
from .reader_substeps_lag_loss import csv_bytes


def overlap(n, *sizes):
    """Bounds for subsets of one population, including an empty population."""
    require(type(n) is int and n >= 0 and len(sizes) >= 2
            and all(type(k) is int and 0 <= k <= n for k in sizes), "Invalid subset size")
    return max(0, sum(sizes)-(len(sizes)-1)*n), min(sizes)


def selective(n, exact, gains, reordered, ranked, ab_kept, ab_lost):
    """Both gains, reorder hits and joint hits refer to the same BA target hits."""
    require(type(n) is int and n > 0 and type(exact) is int and 0 <= exact <= n
            and len(gains) == 2 and all(type(k) is int and k >= 0 for k in (ab_kept, ab_lost))
            and ab_kept+ab_lost <= n, "Invalid paired counts")
    low, high = overlap(exact, *gains)
    result = dict(only_min=low, only_max=high)
    for label, size in (("reordered", reordered), ("ranked", ranked)):
        a, b = overlap(exact, *gains, size)
        result.update({label+"_min": a, label+"_max": b})
    # AB and BA have the same table and initial key. AB success is not a subset
    # of BA success, so use the entire population for this last intersection.
    for label, size in (("ab_kept", ab_kept), ("ab_lost", ab_lost)):
        result.update({label+"_min": max(0, low+size-n), label+"_max": min(high, size)})
    return result


def diagnosis(panel, effect):
    """A paired gain counts an exact original with stop, irrespective of ranks."""
    target, base, negative = (effect[k] for k in ("target", "baseline", "negative"))
    n = panel["calls"]//8
    cell = panel["cells"][target]["BA"]
    changes = [panel["changes"][a+"_to_"+target] for a in (base, negative)]
    main, other = (c["BA"]["exact"] for c in changes)
    ab = changes[0]["AB"]["exact"]
    gains = main["gained"], other["gained"]
    result = selective(n, cell["exact"], gains, cell["edits"]["order"]["both"],
                       cell["exact_joint"], ab["kept"], ab["lost"])
    # Under a correct-key mask only the two operations at that key compete.
    # Otherwise a second-row miss can have the wrong operation, key, or both.
    return dict(target=target, baseline=base, negative=negative, n=n,
                ba_exact=cell["exact"], gained=gains[0], lost=main["lost"],
                gained_over_negative=gains[1], ab_kept=ab["kept"], ab_lost=ab["lost"],
                wrong_operation=n-cell["second"] if target.endswith("_correct") else None,
                both_ranked_without_answer=cell["joint"]-cell["exact_joint"], **result)


def results(folder, end):
    grid = blocks(end)
    for job in schedule():
        step, seed, arm = job
        if step > end:
            continue
        data = json.loads((folder/f"routes-{seed}-{arm}-{step}.json").read_bytes())
        verified(data, job, grid[seed, arm, step])
        for name in PANELS:
            panel = data["scores"][name]
            for effect in effects(panel["cells"]):
                yield dict(step=step, seed=seed, arm=arm, panel=name, **diagnosis(panel, effect))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("end", choices=STEPS, type=int)
    args = cli.parse_args()
    sys.stdout.buffer.write(csv_bytes(list(results(args.folder, args.end))))
