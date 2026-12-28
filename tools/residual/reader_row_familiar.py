"""Separate failures confined to BA edits from failures on a familiar instruction."""

import argparse
from itertools import product
import sys

from sss.records import digest
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, views
from sss.suites.ascii_school.reader_substeps import panels
from .reader_ba_views import census, separate
from .reader_substeps import check_boundary
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_order_windows import check_transition
from .reader_substeps_row_report import (
    ARMS, BLOCKS, REPORTS, SEEDS, SIZES, STEP, analyze, blocks, require,
)


def reversals(pairs):
    """Check the three instruction edits in both directions on the actual tables."""
    require(OMIT == (1, 0), "Changed held-out instruction")
    m = census(pairs)
    for pair, ops, key in product(pairs, PROGRAMS, KEYS):
        group = views(pair, key, ops)
        for name in ("first", "alternative", "second"):
            q = group[name]
            bit = int(name == "second")
            target = list(ops)
            target[bit] ^= 1
            require(q.table == pair[0] and q.ops == tuple(target)
                    and views(pair, q.key, q.ops)[name] == group["original"],
                    "Edited request is not reversible")
    return m


def bounds(m, exact, key, order, strict, ba, familiar_pairs, ba_pairs):
    """The units are familiar starts. Each has one original and five edits."""
    require(type(m) is int and m > 0, "Invalid panel size")
    n = 3*m
    require(all(type(k) is int and 0 <= k <= n for k in (exact, key, order, strict, ba))
            and ba <= m and strict <= min(key, order, m+2*ba) and max(key, order) <= exact
            and key >= 2*exact-n, "Inconsistent original or within-program counts")
    require(len(familiar_pairs) == len(ba_pairs) == 3, "Need three instruction edits")
    edges = []
    for f, o in zip(familiar_pairs, ba_pairs, strict=True):
        # The BA-to-familiar successes also occur once in the other direction.
        # Each remaining pair connects two familiar requests and occurs twice.
        require(type(f) is int and type(o) is int and strict <= f <= exact
                and 0 <= o <= min(f, ba) and (f-o) % 2 == 0
                and f-o <= 2*m, "Inconsistent reverse edits")
        edges.append((f-o)//2)
    u, v, w = edges
    # Three within-program views. Each failed familiar original can also
    # invalidate at most one other group per instruction edit.
    misses = exact-key + exact-order
    direct = exact-misses-3*(n-exact)
    # AA needs its AB partner, AB needs three familiar partners, BB needs two.
    # These intersections exclude key and order edits until we subtract misses.
    by_program = w+max(0, u+v+w-2*m)+max(0, u+v-m)-misses
    lo = max(strict, direct, by_program)
    # BA appears only in AA and BB groups and at most three times per BA error.
    hi = min(key, order, w+min(u, v, w)+min(u, v),
             strict+min(3*(m-ba), w+min(u, v)))
    require(lo <= hi, "Impossible six-view and familiar bounds")
    return dict(total=n, original=exact, key=key, order=order, ba=ba, strict=strict,
                ab_bb=u, ab_bb_alternative=v, aa_ab=w, familiar_min=lo, familiar_max=hi,
                ba_only_min=lo-strict, ba_only_max=hi-strict)


def one(familiar, omitted, m):
    separate(familiar, omitted, m)

    def edits(row):
        return [row["edits"][name]["both"] for name in ("first", "alternative", "second")]

    return bounds(m, familiar["exact"], familiar["edits"]["key"]["both"],
                  familiar["edits"]["order"]["both"], familiar["strict"], omitted["exact"],
                  edits(familiar), edits(omitted))


def two(a, b, changes):
    """Use known strict overlap. Other overlaps are intervals, never matched IDs."""
    n = a["total"]
    require(n == b["total"] and n % 3 == 0, "Unmatched groups")
    kept = check_transition(a["strict"], b["strict"], changes, n)["retained"]
    either = a["strict"]+b["strict"]-kept
    lo = max(kept, a["familiar_min"]+b["familiar_min"]-n)
    hi = min(a["familiar_max"], b["familiar_max"])
    # Only AA and BB can fail exclusively on a BA edit. Their intersection
    # bound uses those 2m starts, or excludes every success at either time.
    only_lo = max(0, lo-either, a["ba_only_min"]+b["ba_only_min"]-2*(n//3))
    only_hi = min(n-either, a["ba_only_max"], b["ba_only_max"], hi-kept)
    lo = max(lo, kept+only_lo)
    # No BA edits on AB. Each correct BA original can support at most one
    # strict AA and one strict BB at the same start. No matched BA IDs needed.
    ab_lo = max(0, kept-2*min(a["ba"], b["ba"]), lo-2*(n//3))
    ab_hi = min(kept, *(x[k] for x in (a, b) for k in ("ab_bb", "ab_bb_alternative", "aa_ab")))
    require(lo <= hi and only_lo <= only_hi and ab_lo <= ab_hi, "Inconsistent retention")
    return dict(strict_kept=kept, familiar_both_min=lo, familiar_both_max=hi,
                ba_only_both_min=only_lo, ba_only_both_max=only_hi,
                ab_strict_kept_min=ab_lo, ab_strict_kept_max=ab_hi)


def measure(panel, split, m):
    check_boundary(panel, split)
    cells = panel["native"]["cells"]
    f, o = [cells[k] for k in ("familiar", "omitted")]
    for tag in ("solver", "blind", "shifted"):
        control = one(f["controls"][tag], o["controls"][tag], m)
        if tag == "solver":
            require(control["strict"] == 3*m and control["ba"] == m, "Missing positive control")
        elif tag == "blind":
            require(control["strict"] == 0 and o["controls"][tag]["strict"] == 0,
                    "Missing negative control")
    return one(f["stages"][-1], o["stages"][-1], m)


def result_rows(grid, end):
    """Read the same table groups from both checkpoints of every reporting pair."""
    data = panels()
    signature = digest(data)
    sizes = {k: reversals(pairs) for k, pairs in data.items()}
    require({k: 2*v for k, v in sizes.items()} == SIZES, "Changed panel size")
    for later in REPORTS:
        if later > end:
            break
        early = later-STEP
        require(early in BLOCKS and later in BLOCKS, "Unregistered pair")
        for seed, arm in product(SEEDS, ARMS):
            a, b = (grid[seed, arm, step] for step in (early, later))
            require(a["design"]["panels"] == b["design"]["panels"] == signature
                    and b["design"]["parent"] == a["sha256"], "Not consecutive")
            for split, m in sizes.items():
                left, right = (x["rows"][-1]["scores"][split] for x in (a, b))
                previous, current = (measure(p, split, m) for p in (left, right))
                changes = right["native"]["cells"]["familiar"]["change"]
                ba = [x["native"]["cells"]["omitted"] for x in (left, right)]
                ba_kept = check_transition(ba[0]["membership"]["strict"], ba[1]["membership"]["strict"],
                                           ba[1]["change"], m)["retained"]
                row = dict(seed=seed, arm=arm, panel=split, earlier=early, later=later,
                           ba_strict_kept=ba_kept)
                for prefix, values in (("before", previous), ("after", current)):
                    row.update({prefix+"_"+k: v for k, v in values.items()})
                yield dict(row, **two(previous, current, changes))


def results(end):
    grid = blocks(end)
    analyze(grid, end)
    return list(result_rows(grid, end))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=REPORTS)
    sys.stdout.buffer.write(csv_bytes(results(parser.parse_args().end)))
