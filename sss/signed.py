"""Versioned, evaluation-only scores. These never qualify or select a candidate."""

from collections import Counter
from math import isfinite, log
from random import Random
from statistics import mean

VERSION = "sss-signed-v1"
OUTCOMES = ("correct", "wrong", "abstain", "failure")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def number(v):
    return type(v) in (int, float) and isfinite(v)


def adjusted(accuracy, baseline):
    """An accuracy of baseline earns zero. Scores can be below −100."""
    check(
        number(accuracy)
        and 0 <= accuracy <= 1
        and number(baseline)
        and 0 <= baseline < 1,
        "Invalid probability or perfect reference",
    )
    return 100 * (accuracy - baseline) / (1 - baseline)


def performance(correct, wrong, abstain=0, failure=0, *, baselines=None):
    counts = [correct, wrong, abstain, failure]
    check(all(type(x) is int and x >= 0 for x in counts), "Invalid outcome count")
    n = correct + wrong + abstain
    accuracy = correct / n if n else None
    net = correct - wrong
    scores = {}
    for name, base in (baselines or {}).items():
        check(
            isinstance(name, str) and name.strip() and number(base) and 0 <= base <= 1,
            "Invalid baseline",
        )
        scores[name] = dict(
            reference=base, score=adjusted(accuracy, base) if n and base < 1 else None
        )
    return dict(
        version=VERSION,
        **dict(zip(OUTCOMES, counts, strict=True)),
        n=n,
        accuracy=accuracy,
        net=net if n else None,
        normalized=100 * net / n if n else None,
        baselines=scores,
    )


def utility(events, costs):
    """Map a stratum to (hit benefit, mistake cost). Normalize symmetric schedules only."""
    check(
        costs
        and all(number(p) and number(m) and p > 0 and m > 0 for p, m in costs.values()),
        "Invalid weights",
    )
    totals = Counter()
    points = weight = 0
    for group, outcome in events:
        check(outcome in OUTCOMES and group in costs, "Unknown outcome or stratum")
        totals[outcome] += 1
        if outcome == "failure":
            continue
        good, bad = costs[group]
        weight += good
        points += good if outcome == "correct" else -bad if outcome == "wrong" else 0
    n = sum(totals.values()) - totals["failure"]
    symmetric = all(p == m for p, m in costs.values())
    return dict(
        n=n,
        failure=totals["failure"],
        points=points if n else None,
        per_case=points / n if n else None,
        normalized=100 * points / weight if weight and symmetric else None,
    )


def transition(before, after):
    """Pair exact outcomes by stable item identity. Never match by position."""
    check(before and before.keys() == after.keys(), "Different items")
    check(
        all(
            type(value) is bool for items in (before, after) for value in items.values()
        ),
        "Expected observed answers",
    )
    c = Counter((b, after[k]) for k, b in before.items())
    kept, gained, lost, missed = (
        c[k] for k in ((True, True), (False, True), (True, False), (False, False))
    )
    return changes(len(before), kept, gained, lost, missed)


def changes(n, retained, gained, lost, unresolved):
    values = (retained, gained, lost, unresolved)
    check(
        type(n) is int
        and n > 0
        and all(type(i) is int and i >= 0 for i in values)
        and sum(values) == n,
        "Unreconciled transition",
    )
    old = retained + lost
    return dict(
        n=n,
        retained=retained,
        gained=gained,
        lost=lost,
        unresolved=unresolved,
        net=gained - lost,
        gain=(gained - lost) / n,
        retention=retained / old if old else None,
    )


def confidence(samples, baseline, bins=10):
    """Whole-answer log likelihood in nats, plus first-token top-label calibration."""
    check(
        number(baseline)
        and 0 < baseline <= 1
        and type(bins) is int
        and 1 <= bins <= 100,
        "Invalid confidence reference",
    )
    buckets = [[] for _ in range(bins)]
    losses = []
    for logp, top, correct in samples:
        check(
            number(logp)
            and logp <= 0
            and number(top)
            and 0 <= top <= 1
            and type(correct) is bool,
            "Invalid probability",
        )
        buckets[min(bins - 1, int(top * bins))].append((top, int(correct)))
        losses.append(-logp)
    check(losses, "No observations")
    groups = [
        dict(
            bin=i,
            n=len(b),
            confidence=mean(x for x, _ in b),
            accuracy=mean(y for _, y in b),
        )
        for i, b in enumerate(buckets)
        if b
    ]
    nats = mean(losses)
    return dict(
        n=len(losses),
        nll=nats,
        bits=(-nats - log(baseline)) / log(2),
        bins=bins,
        calibration=groups,
        ece=sum(a["n"] * abs(a["accuracy"] - a["confidence"]) for a in groups)
        / len(losses),
    )


def clustered(values, *, draws=2000, seed=4201):
    """Percentile interval on equal-weight cluster means or paired differences."""
    xs = list(values)
    n = len(xs)
    check(
        n >= 2 and all(number(x) for x in xs) and type(draws) is int and draws >= 100,
        "Need cluster observations",
    )
    rng = Random(seed)
    estimates = sorted(sum(rng.choices(xs, k=n)) / n for _ in range(draws))
    return dict(
        clusters=n,
        mean=mean(xs),
        draws=draws,
        seed=seed,
        low=estimates[draws // 40],
        high=estimates[draws - 1 - draws // 40],
    )
