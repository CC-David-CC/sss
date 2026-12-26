"""Separate within-program observations from six-view BA groups without rescoring."""

import argparse
from collections import Counter
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_ba_long import BLOCKS, REFERENCE
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, views
from .audit_structured_replication import require
from .reader_ba_long import audit_block, load
from .reader_ordered import audit


def census(pairs):
    # Count each actual call once per view in which it occurs. A request
    # includes its table, key and operations, so permutations are explicit.
    calls = Counter()
    crossed = Counter()
    for pair in pairs:
        for ops in PROGRAMS:
            for key in KEYS:
                group = views(pair, key, ops)
                require(all(group[k].ops == ops for k in ("original", "key", "order")), "Program changed")
                if ops != OMIT:
                    crossed[ops] += any(v.ops == OMIT for v in group.values())
                for name, request in group.items():
                    calls[name, request] += 1
    n = len(pairs)*len(KEYS)
    require(crossed == {(0, 0): n, (0, 1): 0, (1, 1): n}, "Changed fold")
    original = {r for name, r in calls if name == "original"}
    require(len(original) == 4*n and len(calls) == 24*n and all(x == 1 for x in calls.values()),
            "Repeated view")
    for name, request in calls:
        require((request in original) == (name != "order"), "Changed permutation")
    return n


def within(s, n):
    exact = s["exact"]
    key, order = (s["edits"][name] for name in ("key", "order"))
    require(0 <= exact <= n and s["common"]["families"] == n
            and max(0, 2*exact-n, s["strict"]) <= key["both"] <= min(exact, key["flips"])
            and s["strict"] <= order["both"] <= min(exact, n-order["flips"])
            and exact-order["both"] <= order["flips"], "Invalid within-program pairs")
    return exact, key["both"], key["flips"], order["both"], order["flips"], s["strict"]


def separate(familiar, omitted, n):
    a, b = within(familiar, 3*n), within(omitted, n)
    # AA first and BB second each map injectively to BA originals.
    require(a[-1] <= n+2*b[0] and 2*b[-1] <= a[0], "Impossible cross-program coverage")
    # Across all programs, five views each permute the original calls.
    # Only row reordering requires a distinct set of predictions.
    reordered = familiar["common"]["exact"]+omitted["common"]["exact"]-5*(a[0]+b[0])
    require(a[3]+b[3] <= reordered <= 4*n-(a[0]-a[3])-(b[0]-b[3])
            and reordered <= sum(r[4]+2*r[3]-r[0] for r in (a, b)), "Inconsistent reordered answers")
    return a, b


def observations(row, sizes):
    for split, panel in row["scores"].items():
        familiar, omitted = (panel["cells"][k] for k in ("familiar", "omitted"))
        for name, left in familiar["controls"].items():
            separate(left, omitted["controls"][name], sizes[split])
        for i, (left, right) in enumerate(zip(familiar["stages"], omitted["stages"], strict=True), 1):
            yield split, i*2, separate(left, right, sizes[split])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("anchor", type=Path)
    p.add_argument("blocks", type=Path, nargs="*")
    p.add_argument("--all", action="store_true", help="Print every stage and step")
    args = p.parse_args()
    require(file_sha256(args.anchor) == REFERENCE and len(args.blocks) <= len(BLOCKS), "Unknown cohort")
    sizes = {k: census(v) for k, v in tables().items()}
    runs = load(args.anchor)
    audit(runs, "BA", 8)
    for start, path in zip(BLOCKS, args.blocks):
        new = load(path)
        audit_block(runs, new, start)
        runs = new
    print("seed arm step split layer | originals key-both key-flips order-both order-flips six-view"
          " | same columns for BA")
    for run in runs:
        d = run["design"]
        for row in run["rows"]:
            for split, layer, (a, b) in observations(row, sizes):
                if args.all or (layer == 8 and row is run["rows"][-1]):
                    print(d["seed"], d["cell"], row["step"], split, layer, "|", *a, "|", *b)


if __name__ == "__main__":
    main()
