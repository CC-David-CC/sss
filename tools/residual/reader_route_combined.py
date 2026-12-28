"""How many starts passed with both interventions and failed with each alone?"""

import argparse
import json
from pathlib import Path
import sys

from .reader_route_exchange import PANELS, STEPS, blocks, require, schedule, verified
from .reader_substeps_lag_loss import csv_bytes


def limits(n, a, b):
    """Possible count passing both tests in a set of size n."""
    require(all(type(v) is int and 0 <= v <= n for v in (n, a, b)),
            "Invalid population or counts")
    return max(0, a+b-n), min(a, b)


def partition(n, a, b, group, ga, gb):
    """Split two tests by a third, keeping the unknown overlap in each part."""
    lo, hi = limits(group, ga, gb)
    other_lo, other_hi = limits(n-group, a-ga, b-gb)
    return lo, hi, other_lo, other_hi


def absent(part, offset, overlap):
    """Count starts in this part that pass neither single intervention."""
    lo, hi, other_lo, other_hi = part
    return offset+max(lo, overlap-other_hi), offset+min(hi, overlap-other_lo)


def combined(n, base, a, b, joint, base_a, base_b, joint_a, joint_b):
    """Tight integer bounds from the four paired comparisons alone.

    A and B here mean the first-read change alone and the key change alone.
    Split their successes by baseline failure, then by joint success. Both
    partitions must allow the same total overlap between A and B. For each
    feasible overlap, intersect the two subsets in the neither-single cell.
    Within that cell any matching of the two partitions is possible.
    """
    require(all(type(x) is int and 0 <= x <= n for x in
                (n, base, a, b, joint, base_a, base_b, joint_a, joint_b)), "Invalid count")
    miss = partition(n, a, b, n-base, a-base_a, b-base_b)
    hit = partition(n, a, b, joint, joint_a, joint_b)
    lower = max(p[0]+p[2] for p in (miss, hit))
    upper = min(p[1]+p[3] for p in (miss, hit))
    require(lower <= upper, "Four comparisons cannot describe the same starts")
    out_min, out_max = n, 0
    for overlap in range(lower, upper+1):
        size = n-a-b+overlap
        l1, h1 = absent(miss, n-base-(a-base_a)-(b-base_b), overlap)
        l2, h2 = absent(hit, joint-joint_a-joint_b, overlap)
        out_min = min(out_min, max(0, l1+l2-size))
        out_max = max(out_max, min(h1, h2))
    require(0 <= out_min <= out_max <= min(n-base, n-a, n-b, joint), "Invalid result")
    return out_min, out_max


def compare(scores, first, program, metric):
    """Use counted overlaps. Reorder pairs do not have paired transitions."""
    require(first in ("repeat", "row") and program in ("BA", "AB")
            and metric in ("exact", "strict"), "Unknown test")
    cells, changes = scores["cells"], scores["changes"]
    base, left, right, target = "self_free", first+"_free", "self_correct", first+"_correct"
    negative = "shift_correct" if first == "repeat" else "wrong_correct"
    wrong = first+"_swapped"

    def total(key):
        return cells[key][program][metric]

    def kept(a, b):
        change = changes[a+"_to_"+b][program][metric]
        k = change["kept"]
        lo, hi = limits(576, total(a), total(b))
        require(type(k) is int and lo <= k <= hi and total(a) == k+change["lost"]
                and total(b) == k+change["gained"], "Unmatched changes")
        return k

    x, a, b, y = map(total, (base, left, right, target))
    xa, xb, ya, yb = kept(base, left), kept(base, right), kept(left, target), kept(right, target)
    lo, hi = combined(576, x, a, b, y, xa, xb, ya, yb)
    # Each success on a negative control can disqualify at most one target success.
    # Other comparisons can tighten these conservative bounds.
    ca, cb = kept(negative, target), kept(wrong, target)
    return dict(base=x, first_only=a, key_only=b, together=y,
                base_first=xa, base_key=xb, together_first=ya, together_key=yb,
                together_only_min=lo, together_only_max=hi, negative_first=total(negative),
                negative_key=total(wrong), together_negative_first=ca, together_negative_key=cb,
                excluded_min=max(0, lo-ca-cb), excluded_max=min(hi, y-ca, y-cb))


def rows(data):
    for name in PANELS:
        for first in ("repeat", "row"):
            for program in ("BA", "AB"):
                for metric in ("exact", "strict"):
                    yield dict(step=data["step"], seed=data["seed"], arm=data["arm"], panel=name,
                               first=first, program=program, metric=metric,
                               **compare(data["scores"][name], first, program, metric))


def results(folder, end):
    grid = blocks(end)
    for step, seed, arm in schedule():
        if step <= end:
            obj = json.loads((folder/f"routes-{seed}-{arm}-{step}.json").read_bytes())
            verified(obj, (step, seed, arm), grid[seed, arm, step])
            yield from rows(obj)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("end", type=int, choices=STEPS)
    args = parser.parse_args()
    sys.stdout.buffer.write(csv_bytes(list(results(args.folder, args.end))))
