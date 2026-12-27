"""Classify practice fit and subsequent fresh acquisition at fixed boundaries."""

FIRST = 36_864
STEP = 12_288
BLOCKS = (110_592, 122_880, 135_168, 147_456)
MILESTONES = BLOCKS[1::2]


def classify(points, end):
    """Use all composition readings through one milestone, including earlier losses."""
    if end not in MILESTONES or type(end) is not int:
        raise ValueError("Unknown milestone")
    steps = tuple(range(FIRST, end + 1, STEP))
    if tuple(points) != steps or any(type(s) is not int for s in points):
        raise ValueError("Missing, reordered or unexpected boundary")
    fit, high = [], []
    for step in steps:
        practice, fresh = points[step]
        if any(type(n) is not int or not 0 <= n <= limit
               for n, limit in ((practice, 2304), (fresh, 1728))):
            raise ValueError("Invalid stopped-original count")
        if practice * 100 >= 95 * 2304:
            fit.append(step)
        if fresh * 10 >= 9 * 1728:
            high.append(step)
    anchor = fit[0] if fit else None
    if anchor is None:
        return dict(first_fit=None, first_high=next(iter(high), None), at_fit=None,
                    breaks=[], first_pair=None, lag=None, later_drops=[], last_pair=None,
                    qualified=False)
    level = "high" if anchor in high else "low" if points[anchor][1] * 4 < 1728 else "intermediate"
    breaks = [s for s in steps if s > anchor and s not in fit]
    acquired = {s for s in high if s > anchor and s in fit}
    pairs = [s for s in steps if s in acquired and s - STEP in acquired]
    first = pairs[0] if pairs else None
    drops = [s for s in steps if first and s > first and s not in acquired]
    last = end in pairs
    return dict(first_fit=anchor, first_high=next(iter(high), None), at_fit=level,
                breaks=breaks, first_pair=first, lag=first - anchor if first else None,
                later_drops=drops, last_pair=last,
                qualified=level == "low" and not any(s < anchor for s in high)
                and not breaks and last)
