"""Paired aggregated evidence, keeping the seed and table as distinct units."""

from collections import Counter, defaultdict
from random import Random

from .diagnose import need, transitions


def clustered(values, reps=2000):
    """Descriptive 95% percentile interval across tables, conditional on one training history."""
    need(len(values) > 0 and all(len(v) == 2 and v[1] > 0 for v in values), "Empty table")
    numerator, n = map(sum, zip(*values, strict=True))
    if len(values) < 2:
        return dict(n=n, numerator=numerator, mean=numerator/n, tables=len(values), interval=None)
    rng = Random(20261227)
    draws = []
    for _ in range(reps):
        a, b = map(sum, zip(*rng.choices(values, k=len(values)), strict=True))
        draws.append(a/b)
    draws.sort()
    return dict(n=n, numerator=numerator, mean=numerator/n, tables=len(values),
                interval=[draws[int(reps*.025)], draws[int(reps*.975)-1]])


def report_change(left, right, *, detailed=False):
    """Keys are (table, starting key, program). Each common group counts once."""
    counts = transitions(left, right)
    by_table = defaultdict(list)
    for k in left:
        by_table[k[0]].append(int(right[k])-int(left[k]))
    deltas = [(sum(c), len(c)) for c in by_table.values()]
    need(sum(v for v, _ in deltas) == counts["gained"]-counts["lost"], "Mismatched delta")
    result = dict(counts, delta=clustered(deltas))
    if detailed:
        result.update(per_table=deltas)
    return result


def trajectory(before, after, old_labels, new_labels):
    """Intersections, gains, losses and how previously correct answers changed."""
    out = {}
    for name in ("omitted", "familiar", "noncrossing", "crossing"):
        for score in ("strict", "original"):
            def mask(group):
                return {k: r[score] for k, r in group.items()
                        if (k[2] == "BA" if name == "omitted" else k[2] != "BA" and
                            (name == "familiar" or (name == "crossing") == r["crossing"]))}
            out[f"{name}_{score}"] = report_change(mask(before), mask(after), detailed=True)
    for i, source in enumerate(("oracle", "own")):
        matrix = Counter(a[i]+"->"+b[i] for a, b in zip(old_labels, new_labels, strict=True))
        m = out["omitted_original"]
        need(matrix["correct->correct"] == m["retained"] and sum(v for k, v in matrix.items()
             if k.startswith("correct->")) == m["retained"]+m["lost"], "Class counts differ")
        out[source] = dict(sorted(matrix.items()))
    return out
