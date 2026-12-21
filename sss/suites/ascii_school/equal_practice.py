"""Vary co-presentation of the same balanced equality quartets."""

from sss.records import digest

from .exercises import SYMBOLS, different, one, rand, word
from .residual_report import require
from .school import School, verify

ARMS = {"P": "paired", "S": "separated"}


def groups(seed):
    rng = rand(f"equal-pairs-v1/{seed}")
    for block in range(12):
        n = 4 + block % 8
        order = list(range(4))
        rng.shuffle(order)
        for _ in range(4):
            a = word(rng, n - 1, SYMBOLS)
            b = different(rng, a, SYMBOLS)
            # One internal space reserves a training-only namespace.
            pos = rng.randrange(1, n - 1)
            a, b = [x[:pos] + " " + x[pos:] for x in (a, b)]
            rows = []
            for x, y in [(a, a), (a, b), (b, a), (b, b)]:
                row = one(
                    "equal",
                    f"Are these lines the same? Say yes or no.\n{x}\n{y}",
                    "yes" if x == y else "no",
                )
                verify(row)
                rows.append(row)
            yield [rows[j] for j in order]


def mix(planned, arm, seed, excluded):
    require(
        arm in ARMS
        and len(planned) == 2
        and all(len(batch) == 576 for batch in planned),
        "Invalid design",
    )
    seen = set(excluded)
    rows = list(groups(seed))
    result = [[], []]
    for i in range(48):
        dest = result[i // 24]
        offset = 24 * (i % 24)
        dest.extend(planned[i // 24][offset : offset + 20])
        for j in range(4):
            k = i if arm == "P" else i - i % 4 + (i + j) % 4
            row = rows[k][j]
            require(row["id"] not in seen, "Practice overlap")
            seen.add(row["id"])
            lesson = {"skill_id": "ascii.equal", "row": row}
            dest.append(School.example(lesson, digest(lesson)))
    return result


def probes():
    rng = rand("equal-contrast-heldout-v1")
    pairs = []
    for i in range(48):
        a = word(rng, 4 + (i // 4) % 8, SYMBOLS)
        b = different(rng, a, SYMBOLS)
        for x, y in ((a, a), (a, b), (b, a), (b, b)):
            row = one(
                "equal",
                f"Are these lines the same? Say yes or no.\n{x}\n{y}",
                "yes" if x == y else "no",
            )
            pairs.append((row["id"], verify(row)))
    require(len({k for k, _ in pairs}) == 192, "Repeated diagnostic")
    return pairs


def assess(net, score):
    pairs = probes()
    ids = [k for k, _ in pairs]
    passed, loss = score(net, pairs, 4096)
    hits = set(passed)
    require(len(hits) == len(passed) and hits.issubset(ids), "Foreign result")
    return {
        "panel": digest(ids),
        "passed": sorted(hits),
        "exact": len(hits),
        "nll": loss,
        "complete": sum(hits.issuperset(ids[i : i + 4]) for i in range(0, 192, 4)),
    }
