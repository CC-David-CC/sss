"""Cross-check all PREFER marginals, intersections and paired reference measurements."""

from collections import Counter

from sss.suites.ascii_school.reader_key_rank import require
from .reader_key_verify import counts, fields
from .reader_prefer import BITS, FIELDS, N, NAMES, POLICIES, SHIFTS

BIT = {k: 1 << i for i, k in enumerate(BITS)}


def overlap(n, a, b, both):
    require(0 <= max(0, a+b-n) <= both <= min(a, b) <= max(a, b) <= n,
            "Inconsistent intersection")


def histogram(rows, width):
    require(type(rows) is list and 0 < len(rows) <= N, "Missing histogram")
    prior = None
    total = 0
    for row in rows:
        require(type(row) is list and len(row) == width+1 and all(type(x) is int for x in row),
                "Malformed histogram")
        key, n = row[:-1], row[-1]
        require((prior is None or prior < key) and 0 < n <= N, "Unsorted or duplicate bin")
        total += n
        prior = key
    require(total == N, "Incomplete histogram")
    return rows


def total(rows, slot, *names):
    bits = sum(BIT[k] for k in names)
    return sum(n for x, y, n in rows if (x, y)[slot] & bits == bits)


def paired(group, field, a, b):
    """Same-start scores and intersection for a pair of distinct selectors."""
    require(field in ("exact", "strict") and a != b, "Invalid comparison")
    rows = group["paired"]
    i = int(field == "strict")
    return total(rows, i, a), total(rows, i, b), total(rows, i, a, b)


def check_votes(name, group):
    """Rebuild the original hit masks entirely from the separate preference histogram."""
    result = Counter()
    swapped = 0
    for vote, success, same, n in histogram(group["choices"], 3):
        require(vote in (-1, 0, 1) and 0 <= success <= 3 and same in (0, 1),
                "Unexpected choice")
        require(not (same and success in (1, 2)) and (success != 3 or same), "Different correct answers")
        left, right = success & 1, success >> 1
        v = (left, right, right if name == "BA" else left,
             right if vote > 0 else left, right if vote < 0 else left, left or right)
        result[sum(x << i for i, x in enumerate(v))] += n
        swapped += n*(vote > 0)
    observed = Counter()
    for original, strict, n in histogram(group["paired"], 2):
        require(0 <= original < 1 << len(BITS) and 0 <= strict < 1 << len(BITS)
                and original & strict == strict, "Strict success without original")
        require(not strict or strict & BIT["oracle"], "Success outside the attainable set")
        if name == "AB":
            require(bool(strict & BIT["direct"]) == bool(strict & BIT["to_ab"]), "Altered AB group")
        observed[original] += n
    require(result == observed, "Different choices and paired successes")
    return swapped


def check_rotate(group, swapped):
    fields(group["rotated"], SHIFTS)
    for kind, count in SHIFTS.items():
        rows = group["rotated"][kind]
        require(type(rows) is list and len(rows) == count, "Incomplete rotation controls")
        for values in rows:
            require(type(values) is list and len(values) == 4
                    and all(type(x) is int and 0 <= x <= N for x in values), "Invalid rotation")
            exact, strict, kept, stable = values
            # Strict passes shared by both policies must also share their original.
            # Both strict sets fit inside the union of their original successes.
            preferred = group["scores"]["prefer"]
            require(stable <= kept and strict <= exact and
                    preferred["strict"]+strict-stable <= preferred["exact"]+exact-kept,
                    "Incoherent rotation")
            for i, key in enumerate(("exact", "strict")):
                ceiling = total(group["paired"], i, "oracle")
                proposed = group["scores"]["prefer"][key]
                overlap(ceiling, proposed, values[i], values[i+2])
            if swapped in (0, N):
                require(exact == kept == group["scores"]["prefer"]["exact"],
                        "Rotating a constant decision changed an answer")


def verify_program(name, group):
    fields(group, ("n", "scores", "paired", "choices", "rotated"))
    require(type(group["n"]) is int and group["n"] == N, "Different start count")
    fields(group["scores"], POLICIES)
    swapped = check_votes(name, group)
    for k in POLICIES:
        row = group["scores"][k]
        fields(row, FIELDS)
        counts(row, FIELDS, N)
        for j, col in enumerate(("exact", "strict")):
            require(row[col] == total(group["paired"], j, k), "Different original or strict total")
        overlap(N, row["symbol"], row["stop"], row["exact"])
        overlap(N, row["first"], row["second"], row["both_rows"])
        overlap(N, row["both_rows"], row["exact"], row["rows_and_exact"])
    source = group["scores"]["global" if name == "BA" else "direct"]
    require(all(group["scores"]["to_ab"][k] == source[k] for k in FIELDS if k != "strict"),
            "Wrong caller choice on original")
    check_rotate(group, swapped)


def verify_panel(panel, native, assisted):
    fields(panel, NAMES)
    for name, group in panel.items():
        verify_program(name, group)
        direct = group["scores"]["direct"]
        aliases = dict(first="first_row", second="second_row", both_rows="joint")
        ref = native[name]
        require(ref["n"] == N and all(direct[k] == ref[aliases.get(k, k)] for k in FIELDS
                                     if k != "rows_and_exact"), "Changed direct comparison")
    ba = panel["BA"]
    caller = assisted["to_ab"]
    require(ba["scores"]["direct"]["rows_and_exact"] == assisted["direct_rows_and_exact"]
            and all(ba["scores"]["to_ab"][k] == caller[k] for k in
                    ("exact", "strict", "first", "second", "both_rows", "rows_and_exact")),
            "Changed caller comparison")
    for k in ("exact", "strict"):
        left, right, shared = paired(ba, k, "direct", "to_ab")
        require(caller["paired"][k] == dict(kept=shared, gained=right-shared, lost=left-shared),
                "Changed caller intersection")
    return panel
