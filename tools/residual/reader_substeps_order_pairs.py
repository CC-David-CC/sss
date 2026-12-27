"""Pair original stopped answers under rotated practice against phase zero."""

from math import sqrt

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_order import grid
from .reader_substeps import SIZES, require
from .reader_substeps_phase import pin


WIDTHS = {"familiar": 36, "omitted": 12}


def paired(left, right, width):
    """The comparison unit for dispersion is one table, never an edited question."""
    n = len(left)
    require(width in WIDTHS.values() and n == len(right) and n >= 2*width and n % width == 0
            and all(type(v) is int and v in (0, 1) for mask in (left, right) for v in mask),
            "Incomplete or invalid original flags")
    differences = [sum(right[i:i+width])-sum(left[i:i+width]) for i in range(0, n, width)]
    both = sum(x*y for x, y in zip(left, right, strict=True))
    return dict(both=both, lost=sum(left)-both, gained=sum(right)-both, neither=n-sum(left)-sum(right)+both,
                up=sum(x > 0 for x in differences), down=sum(x < 0 for x in differences),
                squares=sum(x*x for x in differences))


def dispersion(counts, baseline, shifted, tables, width):
    """Check public margins and return the sample SD in correct originals per table."""
    keys = ("both", "lost", "gained", "neither", "up", "down", "squares")
    require(set(counts) == set(keys) and all(type(n) is int and n >= 0 for n in counts.values()),
            "Unexpected pair counts")
    both, lost, gained, neither, up, down, squares = (counts[k] for k in keys)
    delta = shifted-baseline
    require(tables >= 2 and width in WIDTHS.values() and both+lost == baseline and both+gained == shifted
            and both+lost+gained+neither == tables*width, "Different stopped totals")
    require(up+down <= tables and up <= gained and down <= lost
            and up-min(width*down, lost) <= delta <= min(width*up, gained)-down
            and up+down <= squares <= min(width*(lost+gained), (up+down)*width**2)
            and (squares-delta) % 2 == 0 and tables*squares >= delta**2, "Impossible paired differences")
    # Even the most concentrated differences must leave a point for each other winning table.
    def max_squares(n, total):
        full, extra = divmod(total-n, width-1)
        return full*width**2 + (n-full) + extra*(extra+2)

    positive = min(gained, up*width, down*width+delta)
    require(squares <= max_squares(up, positive) + max_squares(down, positive-delta),
            "Impossible concentration across tables")
    return sqrt((tables*squares-delta**2)/(tables*(tables-1)))


def anchors(cell, left, right):
    """Bind both masks to the same initial weights and the same field checkpoint."""
    init, stream, phase = cell
    require(cell in grid() and phase in (1, 2), "Not a rotated phase")
    require(left["parent"] == right["parent"] and pin(left["parent"])
            and left["checkpoint"] != right["checkpoint"], "Not a within-parent contrast")
    for arm, k in ((left, 0), (right, phase)):
        require(arm["cell"] == [init, stream, k] and pin(arm["checkpoint"]) and pin(arm["hits_sha256"]),
                "Wrong reader identity")
    return [dict(cell=a["cell"], checkpoint=a["checkpoint"], hits_sha256=a["hits_sha256"])
            for a in (left, right)]


def reduce_pair(cell, left, right, old, new):
    """Only the two anchors and aggregate counts may leave the private directory."""
    pins = anchors(cell, left, right)
    for arm, hits in ((left, old), (right, new)):
        require(digest(hits) == arm["hits_sha256"] and set(hits) == set(SIZES), "Different originals")
        for panel, n in SIZES.items():
            require(set(hits[panel]) == set(WIDTHS) and all(
                len(hits[panel][name]) == n//24*width for name, width in WIDTHS.items()), "Wrong denominator")
    counts = {p: {name: paired(old[p][name], new[p][name], width)
                  for name, width in WIDTHS.items()} for p in SIZES}
    return dict(anchors=pins, counts=counts)


def anchor(cell, first, last, reference=None):
    """Use already checked 36,864 and 49,152 aggregates. Bind the shared 24,576 ancestor."""
    init, stream, phase = cell
    require(cell in grid() and last["design"]["parent"] == first["sha256"]
            and last["design"]["boundary"] == first["rows"][-1]["model"], "Broken history")
    original = init == stream and phase == 0
    for run, step in ((first, 36864), (last, 49152)):
        cfg = run["design"]
        require(run["rows"][-1]["step"] == step and (cfg["seed"], cfg["arch"]) == (init, "packet"),
                "Different reader or endpoint")
        if original:
            require(cfg["schedule"] == "staged", "Different historical control")
        else:
            require(cfg["schedule"] == "order" and cfg["block"] == [*cell, step], "Different rotation")
    if original:
        require(reference is not None and reference["checkpoint"] == last["sha256"]
                and reference["model"] == last["rows"][-1]["model"], "Wrong replay")
        hits = reference["hits_sha256"]
    else:
        require(reference is None, "Cannot replace measured flags")
        hits = last["rows"][-1]["originals_sha256"]
    return dict(cell=list(cell), checkpoint=last["sha256"], parent=first["design"]["parent"], hits_sha256=hits)


def rows(cell, left, right, scores, record):
    """Audit the reduced intersection against published marginal counts."""
    require(set(record) == {"anchors", "counts"} and record["anchors"] == anchors(cell, left, right)
            and set(record["counts"]) == set(SIZES) and len(scores) == 2, "Unexpected comparison")
    results = []
    for panel, n in SIZES.items():
        counts = record["counts"][panel]
        require(set(counts) == set(WIDTHS), "Missing programs")
        for name, width in WIDTHS.items():
            q = counts[name]
            a, b = [r[panel]["native"]["cells"][name]["stages"][-1]["exact"] for r in scores]
            sd = dispersion(q, a, b, n//24, width)
            results.append((*cell, panel, name, a, b, b-a, q["both"], q["gained"], q["lost"],
                            q["neither"], q["up"], n//24-q["up"]-q["down"], q["down"], f"{sd:.2f}"))
    return results


def common_grid(totals):
    """Descriptive two-way contrasts on the nine common-stream cells."""
    from sss.suites.ascii_school.reader_substeps_order import COMMON, PHASES, SEEDS

    expected = {(i, COMMON, p) for i in SEEDS for p in PHASES}
    require(set(totals) == expected and all(type(n) is int and 0 <= n <= 1728 for n in totals.values()),
            "Expected all nine fresh familiar counts")
    row = {i: sum(totals[i, COMMON, p] for p in PHASES)/3 for i in SEEDS}
    column = {p: sum(totals[i, COMMON, p] for i in SEEDS)/3 for p in PHASES}
    mean = sum(totals.values())/9
    return [(i, p, totals[i, COMMON, p], row[i], column[p], mean,
             totals[i, COMMON, p]-row[i]-column[p]+mean) for i in SEEDS for p in PHASES]
