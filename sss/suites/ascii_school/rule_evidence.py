"""Small finite rule controls for ASCII School. No benchmark data or learner state."""

from collections import Counter
from itertools import product
from math import comb, log2

from sss.records import canonical, digest

# Three distinct continuations of each shared linear prefix. Each held-out
# target is a nonnegative decimal integer, followed by one line terminator.
FAMILY = tuple(product(range(1, 5), range(4), range(3)))
TEST = tuple(range(5, 13))
ALPHABET = "0123456789\n"


def oracle(rule, x):
    """Evaluate by finite differences, independently of the candidate polynomial."""
    slope, value, bend = rule
    change = 0
    for _ in range(x):
        value, slope, change = value + slope, slope + change, change + bend
    return value


def infer(observations, lazy):
    passed = []
    count = 0
    shared = {}
    for a, b, c in FAMILY:
        alive = True
        for x, y in observations:
            key = (a, b, x)
            if not lazy or key not in shared:
                shared[key] = a * x + b
                count += 1
            active = shared[key] + c * comb(x, 3) == y
            count += 1
            alive &= active
            if lazy and not alive:
                break
        if alive:
            passed.append((a, b, c))
    return tuple(passed), count


def suffix_model(samples):
    # Predict only the answer. Two prior characters, including the '=' sign.
    counts = Counter()
    for x, y in samples:
        context = f"{x}="[-2:]
        for char in f"{y}\n":
            counts[context + char] += 1
            context = context[-1] + char

    def predict(x):
        context = f"{x}="[-2:]
        result = ""
        for _ in range(5):
            char = max(ALPHABET, key=lambda c: counts[context + c])
            result += char
            if char == "\n":
                break
            context = context[-1] + char
        return result

    def bits(x, y):
        context = f"{x}="[-2:]
        n = 0
        for char in f"{y}\n":
            total = sum(counts[context + c] + 1 for c in ALPHABET)
            n += log2(total / (1 + counts[context + char]))
            context = context[-1] + char
        return n

    return predict, bits, len(canonical(counts))


def observe(truth, condition):
    reveal = {"ambiguous": 2, "distinguishing": 3, "contradiction": 3}[condition]
    samples = [(x, oracle(truth, x)) for x in (0, 1, reveal)]
    if condition == "contradiction":
        samples[-1] = (3, samples[-1][1] + 7)
    before, _ = infer(samples[:2], True)
    candidates, eager = infer(samples, False)
    live, lazy = infer(samples, True)
    if candidates != live or len(before) != 3:
        raise ValueError("Invalid prefix or survivor set")
    if any(x in TEST for x, _ in samples):
        raise ValueError("Teaching overlap")
    row = {
        "condition": condition,
        "initial": len(before),
        "survivors": len(live),
        "eager": eager,
        "lazy": lazy,
        "checks": len(TEST),
        "abstained": 0,
        "correct": 0,
        "changed": 0,
        "support": 0,
        "memorized": 0,
        "suffix_exact": 0,
        "suffix_bits": 0.0,
        "posterior_bits": 0.0,
        "table_bytes": len(canonical(samples)),
        "program_bytes": len(canonical(list(live))),
        "case": digest([samples, truth]),
    }
    predict, bits, state = suffix_model(samples)
    row["suffix_bytes"] = state
    table = dict(samples)
    for x in TEST:
        y = oracle(truth, x)
        row["memorized"] += int(table.get(x) == y)
        row["suffix_exact"] += int(predict(x) == f"{y}\n")
        row["suffix_bits"] += bits(x, y)
        votes = Counter(a * x + b + c * comb(x, 3) for a, b, c in live)
        if not votes:
            row["abstained"] += 1
            row["posterior_bits"] = None
            continue
        if y not in votes:
            raise ValueError("True continuation missing")
        row["support"] += 1
        # Ties go to the lowest prediction. This counts a forced guess even
        # when all surviving hypotheses disagree.
        best = min(votes, key=lambda v: (-votes[v], v))
        row["correct"] += int(best == y)
        row["changed"] += int(best != min(oracle(r, x) for r in before))
        row["posterior_bits"] += log2(len(live) / votes[y])
    return row


def screen():
    out = []
    for treatment in ("ambiguous", "distinguishing", "contradiction"):
        episodes = [observe(rule, treatment) for rule in FAMILY]
        if any(
            r["survivors"]
            != {"ambiguous": 3, "distinguishing": 1, "contradiction": 0}[treatment]
            for r in episodes
        ):
            raise ValueError("Failed oracle")
        totals = {
            key: sum(r[key] for r in episodes) if episodes[0][key] is not None else None
            for key in episodes[0]
            if key not in ("case", "condition")
        }
        out.append(
            dict(
                condition=treatment,
                episodes=len(episodes),
                **totals,
                digest=digest(episodes),
            )
        )
    return out


if __name__ == "__main__":
    print(canonical(screen()).decode())
