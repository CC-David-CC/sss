"""Separate the recovery of an absolute score from overtaking the fixed reader."""

from sss.suites.ascii_school.reader_substeps_row_order import ARMS, ENDS, SEEDS
from sss.suites.ascii_school.reader_substeps_row_recovery import RECOVERY
from .reader_ba_diagnostic import locations
from .reader_row_loss import errors, training
from .reader_substeps import require


def returns(baseline, start, points):
    """Assess all subsequent endpoints, even after the first return."""
    steps = list(points)
    require(len(steps) in (2, 4) and steps == list(RECOVERY.ends[:len(steps)]), "Missing or unordered probes")
    require(all(type(v) is int and 0 <= v <= 1728 for v in (baseline, start, *points.values())),
            "Invalid familiar pair count")
    hits = [t for t, count in points.items() if count >= baseline]
    below = [t for t in steps if hits and t > hits[0] and points[t] < baseline]
    return dict(reference=baseline, start=start, first_at_or_above=hits[0] if hits else None,
                later_below=" ".join(map(str, below)), last=points[steps[-1]],
                change=points[steps[-1]]-start, relative_to_reference=points[steps[-1]]-baseline,
                recovered=all(t in hits for t in RECOVERY.ends[-2:]) if steps[-1] == RECOVERY.ends[-1] else None)


def supplement(grid, readings, end):
    def cell(seed, arm, step, panel, family):
        return grid[seed, arm, step]["rows"][-1]["scores"][panel]["native"]["cells"][family]

    def order(seed, arm, step, panel):
        stage = cell(seed, arm, step, panel, "familiar")["stages"][-1]
        return stage["edits"]["order"]["both"]

    trajectories, periods, failures = [], [], []
    for seed in SEEDS:
        for arm in ARMS:
            steps = [t for t in RECOVERY.ends if t <= end]
            for step in steps:
                for row in training(grid[seed, arm, step]):
                    periods.append(dict(seed=seed, arm=arm, step=step, **row))
                require(periods[-1]["end"] == step, "Unaligned loss windows")
            for panel in ("fresh", "validation"):
                before, start = [order(seed, arm, t, panel) for t in ENDS[-2:]]
                points = {t: order(seed, arm, t, panel) for t in steps}
                trajectories.append(dict(seed=seed, arm=arm, panel=panel, **returns(before, start, points)))
    for r in readings:
        key = {k: r[k] for k in ("seed", "arm", "step", "panel", "orders")}
        c = cell(r["seed"], r["arm"], r["step"], r["panel"], r["orders"])
        parts = errors(c, r["total"])
        require(parts["passed"] == r["order_both"] and parts["joint"] == r["joint"], "Different counts")
        trace = locations(c, "helper")
        failures.append(dict(**key, **parts, trace_first=trace["first"], trace_second=trace["second"],
                             trace_both=trace["both"], trace_joint=trace["exact_both"]))
    return dict(recovery=trajectories, periods=periods, failures=failures)
