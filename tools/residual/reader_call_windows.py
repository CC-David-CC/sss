"""Bound changes in the two individual reads needed for a stopped BA path."""

import sys
from itertools import product

from sss.suites.ascii_school.reader_substeps import ENDPOINTS, SCHEDULES, SEEDS, panels
from .reader_key_emission import calls, destinations
from .reader_substeps import require
from .reader_substeps_curricula import streams
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_order_windows import check_transition
from .reader_substeps_paired import ARCHES
from .reader_substeps_trajectories import history, linked


def transfer(n, neither, old_strict, both, new_strict, kept):
    """From two failed component tests to two passes, using only known counts."""
    require(all(type(x) is int and 0 <= x <= n for x in
                (n, neither, old_strict, both, new_strict, kept)) and n > 0
            and neither + old_strict <= n and kept <= old_strict
            and kept <= new_strict <= both and old_strict + new_strict - kept <= n,
            "Inconsistent component or strict counts")
    # The old strict set is disjoint from old neither. Among the new strict
    # successes exactly new_strict-kept come from outside that old strict set.
    fresh = new_strict - kept
    strict_lo = max(0, neither + fresh - (n - old_strict))
    strict_hi = min(neither, fresh)
    lo = max(strict_lo, neither + both - n)
    hi = min(neither, both - kept)
    require(lo <= hi and strict_lo <= strict_hi <= hi, "Inconsistent transition")
    return lo, hi, strict_lo, strict_hi


def side(panel, prompt, pieces, n):
    """Score single calls on the required inputs and the chain on its own key."""
    tests = panel["reuse"][prompt]
    free, shift, start = (tests[m]["omitted"] for m in ("free", "shift", "original"))
    native = panel["native"]["cells"]["omitted"]
    require(native["membership"]["n"] == n == pieces["ba_starts"]
            and all(x["first"] == free["first"] and x["valid"] == free["valid"]
                    for x in (shift, start))
            and free["first"] == pieces["b_correct"]
            and pieces["ba_strict"] <= pieces["ba_both"] <= free["exact"] <= n,
            "Inconsistent BA path or controls")
    return dict(b=pieces["b_correct"], a=pieces["a_at_true_key"], both=pieces["ba_both"],
                b_only=pieces["b_only"], a_only=pieces["a_only"], neither=pieces["neither"],
                final_only=free["exact"]-free["both"], strict=pieces["ba_strict"],
                shifted_final=shift["exact"], start_final=start["exact"],
                native_strict=native["membership"]["strict"])


def interval(n, early, late, path_change, native_change):
    matched = check_transition(early["strict"], late["strict"], path_change, n)
    native = check_transition(early["native_strict"], late["native_strict"], native_change, n)
    kept = matched["retained"]
    out = dict(n=n, path_kept=kept, native_kept=native["retained"])
    for label, values in (("before", early), ("after", late)):
        out.update({label+"_"+k: v for k, v in values.items()})
    for a, b, label, strict in ((early, late, "neither_to_both", "neither_to_strict"),
                                (late, early, "both_to_neither", "strict_to_neither")):
        low, high, slo, shi = transfer(n, a["neither"], a["strict"], b["both"], b["strict"], kept)
        out.update({label+"_min": low, label+"_max": high, strict+"_min": slo, strict+"_max": shi})
    return out


def series(seed, arch, schedule, blocks, sizes):
    for name, n in sizes.items():
        previous = {}
        for end, block in zip(ENDPOINTS, blocks, strict=True):
            row = block["rows"][-1]
            require(row["step"] == end, "Unexpected boundary")
            score = row["scores"][name]
            for prompt, pieces in calls(score, 2*n):
                values = side(score, prompt, pieces, n)
                if prompt in previous:
                    start, prior = previous[prompt]
                    path = score["reuse"][prompt]["free"]["omitted"]
                    native = score["native"]["cells"]["omitted"]
                    yield dict(seed=seed, arch=arch, schedule=schedule, panel=name, prompt=prompt,
                               earlier=start, later=end, **interval(n, prior, values, path["change"],
                                                                  native["change"]))
                previous[prompt] = end, values


def results():
    sizes = {}
    for name, pairs in panels().items():
        for table, order in pairs:
            require(destinations(table) == destinations(order), "Different B permutation")
        sizes[name] = len(pairs)*12
    require(sizes == {"practice": 768, "fresh": 576, "validation": 576}, "Unexpected panels")
    rows = []
    for seed in SEEDS:
        streams(seed, "interleaved", 49152, "total")
        ref = history(seed, "packet", "staged")
        for arch, schedule in product(ARCHES, SCHEDULES):
            blocks = ref if (arch, schedule) == ("packet", "staged") else history(seed, arch, schedule)
            for x, y in zip(ref, blocks, strict=True):
                linked(x, y)
            rows.extend(series(seed, arch, schedule, blocks, sizes))
    require(len(rows) == 324, "Incomplete comparison")
    return rows


if __name__ == "__main__":
    sys.stdout.buffer.write(csv_bytes(results()))
