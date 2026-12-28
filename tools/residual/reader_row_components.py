"""Compare native BA successes with both independent calls on the same starts."""

import argparse
import sys

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import panels
from .reader_key_emission import calls, destinations
from .reader_row_calls import requests
from .reader_row_first import intersection
from .reader_substeps import check_boundary
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_order_outcomes import location_counts
from .reader_substeps_row_report import ARMS, BLOCKS, REPORTS, SEEDS, SIZES, analyze, blocks, require


def gaps(n, native, value):
    """No item identities are assumed between native and separate requests."""
    a, b, both = value["a_at_true_key"], value["b_correct"], value["ba_both"]
    neither = value["neither"]
    exact, ranked, strict = (native[k] for k in ("exact", "joint", "strict"))
    require(type(n) is int and n > 0 and value["ba_starts"] == native["total"] == n
            and all(type(k) is int and 0 <= k <= n for k in (a, b, both, neither, exact, ranked, strict))
            and both <= min(a, b) and neither == n-a-b+both
            and max(ranked, strict) <= exact, "Different starts or inconsistent joint counts")
    result = {}
    for name, hits, misses in (("a_missed", exact, n-a), ("both_missed", exact, neither),
                               ("ranked_both_missed", ranked, neither),
                               ("strict_both_missed", strict, neither)):
        lo, hi = intersection(n, (hits, hits), (misses, misses))
        result.update({name+"_min": lo, name+"_max": hi})
    return result


def compare(scores, panel):
    n = SIZES[panel]//2
    check_boundary(scores, panel)
    native = location_counts(scores["native"]["cells"]["omitted"], n)
    responses = dict(calls(scores, 2*n))
    value, key = responses["26"], responses["30"]
    return dict(n=n, native=native["exact"], ranked=native["joint"], strict=native["strict"],
                retained=native["retained"], lost=native["lost"], gained=native["gained"],
                b_valid_key=key["b_legal"], b_key=key["b_correct"], b_value=value["b_correct"],
                a_at_true_key=value["a_at_true_key"], translated_path=value["ba_both"],
                direct_path=key["ba_both"], neither=value["neither"], **gaps(n, native, value))


def results(end):
    data = panels()
    signature = digest(data)
    for panel, pairs in data.items():
        require(2*requests(pairs) == SIZES[panel], "Wrong first call")
        for table, other in pairs:
            require(destinations(table) == destinations(other), "Changed intermediate keys")
    grid = blocks(end)
    analyze(grid, end)
    for step in BLOCKS:
        if step > end:
            break
        for seed in SEEDS:
            for arm in ARMS:
                item = grid[seed, arm, step]
                require(item["design"]["panels"] == signature, "Changed table census")
                for panel in SIZES:
                    row = compare(item["rows"][-1]["scores"][panel], panel)
                    yield dict(step=step, seed=seed, arm=arm, panel=panel, **row)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("end", choices=REPORTS, type=int)
    sys.stdout.buffer.write(csv_bytes(list(results(cli.parse_args().end))))
