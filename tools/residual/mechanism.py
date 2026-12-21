"""Episode-level evidence on the existing finite-rule development family."""

import csv
import sys
from math import comb

from sss.suites.ascii_school.rule_evidence import FAMILY, infer, oracle


def apply(rule, x):
    a, b, c = rule
    return a * x + b + c * comb(x, 3)


def verify(rule, trace, truth):
    # Check the entire explanation including first and second differences.
    if rule not in FAMILY or len(trace) != 13:
        return False
    a, b, c = rule
    for x, (y, d, e) in enumerate(trace):
        if y != oracle(truth, x) or (x == 0 and (y, d, e) != (b, a, 0)):
            return False
        if x < 12 and trace[x + 1] != (y + d, d + e, e + c):
            return False
    return True


def episode(truth, policy):
    samples = {x: oracle(truth, x) for x in (0, 1, 3)}
    matches, _ = infer(samples.items(), True)
    if len(matches) != 1:
        raise ValueError("Ambiguous rule")
    a, b, c = matches[0]
    if policy == "shortcut":
        c = 0
    elif policy != "family":
        raise ValueError("Unknown policy")
    rule = a, b, c

    def predict(x):
        return samples[x] if x in samples else apply(rule, x)

    trace = [(predict(x), a + c * comb(x, 2), c * x) for x in range(13)]
    # Intervene on the slope. Require correct values before and after.
    shifted = (a % 4 + 1, b, c)
    actual = (truth[0] % 4 + 1, *truth[1:])
    return {
        "policy": policy,
        "episode": FAMILY.index(truth),
        "reproduce": all(predict(x) == samples[x] for x in samples),
        "interpolate": predict(2) == oracle(truth, 2),
        "extrapolate": all(predict(x) == oracle(truth, x) for x in range(5, 13)),
        "invariant": all(
            predict(x + 3) - 3 * predict(x + 2) + 3 * predict(x + 1) - predict(x)
            == truth[2]
            for x in range(10)
        ),
        "intervention": all(
            predict(x) == oracle(truth, x) and apply(shifted, x) == oracle(actual, x)
            for x in range(4, 9)
        ),
        "recovery": rule == truth,
        "composition": predict(predict(3)) == oracle(truth, oracle(truth, 3)),
        "explanation": verify(rule, trace, truth),
    }


if __name__ == "__main__":
    rows = [episode(t, p) for t in FAMILY for p in ("shortcut", "family")]
    writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
