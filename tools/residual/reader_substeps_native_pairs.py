"""Pair native six-view successes across three saved composition boundaries."""

from .reader_substeps import SIZES, require
from .reader_substeps_trajectories import linked


def joint(left, right, width):
    """Count shared and exclusive retained successes without exporting masks."""
    require(width in (12, 36) and len(left) == len(right) == 3, "Expected three boundaries")
    n = len(left[0])
    require(n >= 2*width and n % width == 0, "Partial table")
    kept, new = [], []
    for base, prev, end in (left, right):
        require(all(len(row) == n and all(type(v) is int and v in (0, 1) for v in row)
                    for row in (base, prev, end)), "Invalid strict mask")
        hits = [a*b for a, b in zip(prev, end, strict=True)]
        kept.append(hits)
        new.append(sum(hit*(1-old) for hit, old in zip(hits, base, strict=True)))
    a, b = kept
    shared = sum(x*y for x, y in zip(a, b, strict=True))
    deltas = [sum(a[i:i+width])-sum(b[i:i+width]) for i in range(0, n, width)]
    return dict(shared=shared, left=sum(a)-shared, right=sum(b)-shared,
                neither=n-sum(a)-sum(b)+shared, left_new=new[0], right_new=new[1],
                wins=sum(d > 0 for d in deltas), losses=sum(d < 0 for d in deltas),
                squares=sum(d*d for d in deltas))


def cells(blocks, panel, order):
    return [b["rows"][-1]["scores"][panel]["native"]["cells"][order] for b in blocks]


def align(left, right):
    for a, b in zip(left, right, strict=True):
        linked(a, b)
    for arm in (left, right):
        require([b["rows"][-1]["step"] for b in arm] == [24576, 36864, 49152],
                "Wrong composition boundaries")
        for a, b in zip(arm, arm[1:]):
            require(a["sha256"] == b["design"]["parent"] and
                    a["rows"][-1]["model"] == b["design"]["boundary"], "Broken link")
    return [[b["sha256"] for b in arm] for arm in (left, right)]


def extract(left, right):
    """Accept the private blocks decoded by reader_substeps_compare.read."""
    pins = align(left, right)
    result = {}
    for panel, n in SIZES.items():
        result[panel] = {}
        for name, width in (("familiar", 36), ("omitted", 12)):
            masks = [[c["groups"] for c in cells(arm, panel, name)] for arm in (left, right)]
            require(len(masks[0][0]) == n//24*width, "Wrong panel size")
            result[panel][name] = joint(*masks, width)
    return dict(pins=pins, counts=result)


def check_counts(row, left, right, n, width):
    """Check the overlap against public marginals and consecutive transitions."""
    keys = ("shared", "left", "right", "neither", "left_new", "right_new", "wins", "losses", "squares")
    require(set(row) == set(keys) and all(type(v) is int and v >= 0 for v in row.values()),
            "Unexpected count")
    both, a, b, neither, na, nb, wins, losses, squares = (row[k] for k in keys)
    require(both+a+b+neither == n, "Wrong total")
    for cells_in_arm, count, new in ((left, both+a, na), (right, both+b, nb)):
        first, middle, last = cells_in_arm
        kept = last["change"]["retained"]
        prior = middle["change"]["retained"]
        require(all(c["membership"]["n"] == n for c in cells_in_arm) and count == kept
                and first["membership"]["strict"] == prior+middle["change"]["lost"]
                and max(0, kept-prior) <= new <= min(kept, middle["membership"]["strict"]-prior),
                "Retained or new groups disagree")
    m = n//width
    require(wins+losses <= m and wins <= a and losses <= b
            and wins-min(width*losses, b) <= a-b <= min(width*wins, a)-losses
            and wins+losses <= squares <= min(width*(a+b), (wins+losses)*width**2)
            and (squares-a+b) % 2 == 0 and m*squares >= (a-b)**2, "Impossible table differences")
    return ((m*squares-(a-b)**2)/(m*(m-1)))**.5


def comparison(left, right, record):
    require(set(record) == {"pins", "counts"} and record["pins"] == align(left, right)
            and set(record["counts"]) == set(SIZES), "Different endpoints")
    rows = []
    for panel, n in SIZES.items():
        counts = record["counts"][panel]
        require(set(counts) == {"familiar", "omitted"}, "Missing family")
        for name, width in (("familiar", 36), ("omitted", 12)):
            q = counts[name]
            sd = check_counts(q, cells(left, panel, name), cells(right, panel, name), n//24*width, width)
            rows.append((left[0]["design"]["seed"], panel, name, q["shared"], q["left"], q["right"],
                         q["neither"], q["left_new"], q["right_new"], q["wins"],
                         n//24-q["wins"]-q["losses"], q["losses"], f"{sd:.2f}"))
    return rows


def staged(private):
    """Reduce one private map of seed -> reader -> three exact input directories."""
    from .reader_substeps_compare import read

    def arm(seed, arch):
        blocks = [read(p) for p in private[seed][arch]]
        for b in blocks:
            cfg = b["design"]
            require((cfg["seed"], cfg["arch"], cfg["schedule"]) ==
                    (int(seed), arch, "staged"), "Wrong source")
        return blocks

    require(set(private) == {"7612", "7613", "7614"}, "Incomplete cohort")
    return {seed: extract(arm(seed, "packet"), arm(seed, "sequence")) for seed in sorted(private)}


def audit(records):
    """Recover margins, exposure, source hashes and retained counts from public rows."""
    from .reader_substeps_trajectories import SEEDS, cohort
    from .reader_substeps_field_summary import table

    require(set(records) == set(map(str, SEEDS)), "Incomplete cohort")
    arms = [cohort(a, "staged") for a in ("packet", "sequence")]
    rows = []
    for seed in SEEDS:
        rows.extend(comparison(arms[0][seed][1:], arms[1][seed][1:], records[str(seed)]))
    return table("Seed|Panel|Order|Both|P only|S only|Neither|P new|S new|P wins|Ties|S wins|SD", rows)


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    from .reader_substeps_fields import ROOT

    parser = argparse.ArgumentParser()
    parser.add_argument("--paths", type=Path, help="Private JSON map to reduce instead of auditing")
    args = parser.parse_args()
    if args.paths:
        paths = json.loads(args.paths.read_bytes())
        private = {s: {a: list(map(Path, files)) for a, files in by_arch.items()}
                   for s, by_arch in paths.items()}
        print(json.dumps(staged(private), separators=(",", ":"), allow_nan=False))
    else:
        print(audit(json.loads((ROOT/"native-pairs.json").read_bytes())))
