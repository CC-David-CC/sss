"""Describe full-response changes using the verified 7310 development aggregates."""

import argparse
from collections import Counter
import csv
import sys

from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT
from .structured_continuation import PRIOR, chain, require, transitions


def changes(n, original, edit, relevant):
    """Count exclusive successes and bound changed responses with two failures."""
    after, both, flips = (edit[k] for k in ("correct", "both", "flips"))
    require(type(n) is int and n > 0 and type(relevant) is bool and
            all(type(x) is int and 0 <= x <= n for x in (original, after, both, flips)),
            "Invalid paired counts")
    before_only, after_only = original-both, after-both
    neither = n-original-after_only
    require(min(before_only, after_only, neither) >= 0, "Impossible pair overlap")
    if relevant:
        # Two correct responses differ. A one-sided success can change or stay fixed.
        low = max(0, flips-both-before_only-after_only)
        high = min(neither, flips-both)
    else:
        # A single correct response forces a flip. Two correct responses agree.
        low = high = flips-before_only-after_only
    require(0 <= low <= high <= neither, "Impossible response changes")
    return dict(both=both, original_only=before_only, edit_only=after_only,
                neither=neither, flips=flips, wrong_min=low, wrong_max=high)


def overlap(n, previous, current, retained, a, b):
    """Each edit success is a subset of that probe's correct originals."""
    require(type(n) is int and n > 0 and
            all(type(x) is int and 0 <= x <= n for x in (previous, current, retained, a, b)),
            "Invalid retention counts")
    union = previous+current-retained
    require(union <= n and retained <= min(previous, current) and a <= previous and b <= current,
            "Impossible original retention")
    return max(0, a+b-union), min(a, b, retained)


def window(parent, rows):
    """Include the first comparison to 835,584. Count attempts, including repeats."""
    require(parent["step"] == 835584 and len(rows) in (8, 16, 24, 32), "Wrong probe range")
    for i in range(0, len(rows), 8):
        transitions(rows[i-1] if i else parent, rows[i:i+8])
    for name in RELEVANT+NUISANCE:
        totals = Counter()
        before = parent
        for row in rows:
            part = changes(48, row["exact"], row["edits"][name], name in RELEVANT)
            low, high = overlap(48, before["exact"], row["exact"], row["exact_change"]["retained"],
                                before["edits"][name]["both"], part["both"])
            # Passing every edit twice implies passing this one twice.
            low = max(low, row["groups_change"]["retained"])
            require(low <= high, "Impossible complete-family retention")
            totals.update(part, retained_min=low, retained_max=high)
            before = row
        yield dict(edit=name, attempts=len(rows)*48, **totals)


def report(end):
    require(end in (884736, 933888, 983040, 1032192), "Unregistered endpoint")
    runs, pin = chain([PRIOR.with_name(f"pair{s}.json") for s in range(147456, end+1, 49152)])
    for expected, run in zip(("continue", "full_ft"), runs, strict=True):
        require(run["branch"] == expected, "Unexpected arm")
        first, *rest = [r for r in run["rows"] if r["step"] >= 835584]
        require(rest[-1]["step"] == end, "Missing probe")
        for row in window(first, rest):
            yield dict(endpoint=end, pair_sha256=pin, branch=expected, **row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int)
    records = list(report(parser.parse_args().end))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
