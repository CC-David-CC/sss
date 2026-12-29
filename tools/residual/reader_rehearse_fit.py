"""Predeclared familiar-practice and delayed acquisition checks for REHEARSE."""

from sss.suites.ascii_school.reader_key_rank import require

FAMILIAR = ("AA", "AB", "BB")
GRID = tuple(range(0, 27649, 3072))
MILESTONES = (12288, 24576)
FIT = 274       # ceil(.95 * 288)
HIGH = 260      # ceil(.90 * 288)
LOW = 72        # strictly below .25 * 288
STRICT = 87     # ceil(.90 * 96)


def familiar(scores):
    """Only original AA, AB and BB. Do not count a BA view even as an edit."""
    values = [scores[k] for k in FAMILIAR]
    require(all(type(n) is int and 0 <= n <= 96 for n in values), "Unexpected familiar count")
    return sum(values)


def category(n):
    require(type(n) is int and 0 <= n <= 288, "Invalid fresh count")
    return "low" if n < LOW else "high" if n >= HIGH else "intermediate"


def diagnose(practice, fresh):
    """One paired seed and arm. The first fit is fixed, including when it occurs at zero."""
    for grid in (practice, fresh):
        require(set(grid) == set(GRID) and all(type(t) is int for t in grid), "Wrong acquisition readings")
        for n in grid.values():
            category(n)

    def first(predicate):
        return next((t for t in GRID if predicate(t)), None)

    def joint(t):
        return practice[t] >= FIT and fresh[t] >= HIGH

    acquired = all(joint(t) for t in MILESTONES)
    stall = all(practice[t] < 144 and fresh[t] < LOW for t in MILESTONES)
    status = "acquired" if acquired else "stall" if stall else "unresolved"
    start = first(lambda t: practice[t] >= FIT)
    high = first(lambda t: fresh[t] >= HIGH)
    result = dict(triage=status, first_fit=start, first_high=high, fresh_at_fit=None, initial=None,
                  earlier_high=None, post_fit_checks=None, fit_lost=None, fit_back=None,
                  pair_start=None, pair_end=None, lag_to_first=None, lag_to_pair=None,
                  later_joint_drop=None, last_pair=None, sustained=0, trajectory="no_fit")
    if start is None:
        return result
    later = GRID[GRID.index(start)+1:]
    initial = category(fresh[start])
    earlier = high is not None and high < start
    lost = first(lambda t: t > start and practice[t] < FIT)
    back = first(lambda t: lost is not None and t > lost and practice[t] >= FIT)
    first_pair = next(((a, b) for a, b in zip(later, later[1:]) if joint(a) and joint(b)), None)
    last_pair = len(later) >= 2 and all(joint(t) for t in GRID[-2:])
    passed = initial == "low" and not earlier and lost is None and last_pair
    if initial == "high":
        label = "high_at_fit"
    elif earlier:
        label = "previously_high"
    elif initial == "intermediate":
        label = "intermediate_at_fit"
    elif lost is not None:
        label = "practice_interrupted"
    elif len(later) < 2:
        label = "short_followup"
    elif passed:
        label = "sustained_late"
    elif first_pair:
        label = "later_drop"
    elif joint(GRID[-1]):
        label = "unconfirmed_final"
    else:
        label = "no_late_pair"
    result.update(fresh_at_fit=fresh[start], initial=initial, earlier_high=int(earlier),
                  post_fit_checks=len(later), fit_lost=lost, fit_back=back, last_pair=int(last_pair),
                  sustained=int(passed), trajectory=label)
    if first_pair:
        a, b = first_pair
        drop = first(lambda t: t > b and not joint(t))
        result.update(pair_start=a, pair_end=b, lag_to_first=a-start, lag_to_pair=b-start,
                      later_joint_drop=drop)
    return result


def shared(counts, timestamps, required):
    """Count starts right at each requested time, without counting intervening readings."""
    stamps = tuple(timestamps)
    required = tuple(required)
    require(stamps == tuple(sorted(set(stamps))) and len(stamps) > 0
            and all(type(t) is int and t >= 0 for t in stamps), "Expected unique ordered readings")
    require(required and set(required) <= set(stamps) and len(set(required)) == len(required)
            and all(type(t) is int for t in required), "Missing or duplicate milestone")
    wanted = sum(1 << stamps.index(t) for t in required)
    total = hits = 0
    prior = -1
    for mask, n in counts:
        require(type(mask) is int and type(n) is int and prior < mask < 1 << len(stamps)
                and 0 < n <= 96, "Expected a sorted success histogram")
        prior = mask
        total += n
        hits += n if mask & wanted == wanted else 0
    require(total == 96, "Wrong number of starts")
    return hits
