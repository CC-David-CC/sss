"""Relate an earlier callable B read to later BB and BA on the same tables and keys."""

import argparse
import sys

from sss.suites.ascii_school.reader_compose import KEYS, Request, views
from sss.suites.ascii_school.reader_substeps import field, panels
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .reader_ba_diagnostic import locations
from .reader_ba_first import aligned
from .reader_ba_instructions import separate
from .reader_row_first import intersection
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_row_report import ARMS, FORK, REPORTS, SEEDS, SIZES, analyze, blocks, require
from .reader_substeps_trajectories import history


def requests(pairs):
    """Check the single-call bridge, changed instruction and both BB edits."""
    n = aligned(pairs)
    for pair in pairs:
        for key in KEYS:
            bb = views(pair, key, (1, 1))
            b = Request(pair[0], key, (1,))
            x, value = field(b, 26)
            y, address = field(b, 30)
            require(x == bb["original"].inputs()[0] and y == (*x[:-1], 30)
                    and value == (address[0]+PAYLOAD, STOP) and address[1] == STOP,
                    "Unmatched B call")
            for name in ("original", "second"):
                q = bb[name]
                a = Request(pair[0], address[0], (q.ops[1],))
                require(q.trace() == b.trace()+a.trace() and a.answer() == q.answer(),
                        "Wrong continuation")
            require(bb["original"].answer() == bb["order"].answer() != bb["key"].answer(),
                    "Wrong invariant or contrast")
    return n


def span(n, familiar, within, crossing, ba, key, order):
    """Bound correct BB triples that also fail BA. Counts need no item IDs."""
    require(all(type(v) is int for v in (n, familiar, within, crossing, ba, key, order))
            and n > 0 and 0 <= within <= n and 0 <= crossing <= ba <= n
            and 0 <= key <= familiar <= 3*n and 0 <= order <= familiar, "Invalid panel")
    # AA + AB equals their union plus their known intersection. BB and BA
    # have a known intersection too, and their union fits in n.
    lo = max(crossing, familiar-n-within)
    hi = min(n, familiar-2*within, n-ba+crossing)
    require(lo <= hi, "Impossible instruction pairs")
    # Among BB successes outside BA, lose at most all the key failures
    # and all the reorder failures on correct familiar originals.
    lower = max(0, lo-crossing-(familiar-key)-(familiar-order))
    upper = min(hi-crossing, key, order)
    return dict(bb_min=lo, bb_max=hi, contrast_min=lower, contrast_max=upper)


def calls(scores, n):
    out = {}
    for prompt, kind in (("26", "value"), ("30", "key")):
        results = scores["reuse"][prompt]
        free = results["free"]["omitted"]
        first = free["first"]
        familiar = results["free"]["familiar"]["first"]
        # Each A request starts AA and AB. Each B starts BB and BA.
        require(0 <= first <= free["valid"] <= n and 0 <= familiar-first <= 2*n
                and familiar+first == 2*scores["fields"][prompt]["stages"][-1]["exact"]
                and free["both"]+free["lost_after_first"] == first
                and 0 <= free["both"] <= free["exact"] <= free["valid"], "Unmatched single reads")
        out[kind] = first
        out[kind+"_a"] = (familiar-first)//2
        out[kind+"_valid"] = free["valid"]
        out[kind+"_path"] = free["both"]
        for arm in ("free", "shift", "original"):
            row = results[arm]["omitted"]
            require(row["first"] == first and row["membership"]["n"] == n
                    and 0 <= row["exact"] <= n, "Different starting call")
            out[kind+"_"+arm] = row["exact"]
    return out


def compare(early, scores, n):
    f, b = (scores["native"]["cells"][k] for k in ("familiar", "omitted"))
    familiar, ba = (cell["stages"][-1] for cell in (f, b))
    aa, bb = separate(familiar, ba, n, "second")
    key, order = (familiar["edits"][k]["both"] for k in ("key", "order"))
    limits = span(n, familiar["exact"], aa["both"], bb["both"], ba["exact"], key, order)
    current = calls(scores, n)
    lost = intersection(n, *((v, v) for v in (early["value"], early["key"],
                                              n-current["value"], n-current["key"])))
    joint = intersection(n, lost, (limits["contrast_min"], limits["contrast_max"]))
    path = locations(b, "native")
    hit = intersection(n, joint, (path["first"], path["first"]))
    controls = b["controls"]
    require(controls["solver"]["strict"] == n and controls["blind"]["strict"] == 0,
            "Invalid behavioral anchors")
    return dict(n=n, old_value=early["value"], old_key=early["key"], **current,
                lost_min=lost[0], lost_max=lost[1], familiar=familiar["exact"],
                key_pairs=key, order_pairs=order, aa_ab=aa["both"], bb_ba=bb["both"],
                aa_ab_flips=aa["flips"], bb_ba_flips=bb["flips"], ba=ba["exact"],
                ba_first=path["first"], ba_second=path["second"], **limits,
                joint_min=joint[0], joint_max=joint[1], ranked_min=hit[0], ranked_max=hit[1])


def readings(end):
    grid = blocks(end)
    analyze(grid, end)
    sizes = {s: requests(p) for s, p in panels().items()}
    require(sizes == {s: n//2 for s, n in SIZES.items()}, "Panel changed")
    for seed in SEEDS:
        parent = history(seed, "packet", "staged", 24576)[-1]
        base = parent["rows"][-1]["scores"]
        steps = sorted(t for s, a, t in grid if s == seed and a == "original" and t > FORK)
        for panel, n in sizes.items():
            early = calls(base[panel], n)
            for step in steps:
                for arm in ARMS:
                    run = grid[seed, arm, step]
                    require(run["design"]["panels"] == parent["design"]["panels"], "Different tables")
                    scores = run["rows"][-1]["scores"][panel]
                    yield dict(seed=seed, panel=panel, step=step, arm=arm, **compare(early, scores, n))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("end", choices=REPORTS, type=int)
    sys.stdout.buffer.write(csv_bytes(list(readings(cli.parse_args().end))))
