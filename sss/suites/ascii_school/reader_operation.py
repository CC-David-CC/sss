"""Second-operation access on the final frozen packet readers."""

from itertools import product

from .reader_compose import KEYS, PROGRAMS
from .reader_route_exchange import NAMES
from .reader_substeps_row_order import ARMS, SEEDS, check

PLAN = "9c1c0408c8bb3de0e7f9b4dcf382209871c10fee7bfecf85964516d8f7272f14"
FIRST = ("self", "repeat", "shift")
KEY = ("free", "correct", "swapped")
OP = ("any", "asked", "other")
AXES = (FIRST, KEY, OP)
CONDITIONS = tuple(product(*AXES))
CELLS = tuple("_".join(x) for x in CONDITIONS)
CRITERIA = ("exact", "strict")
SOURCES = {
    (7612, "original"): "0838f2c64c9faabe9dbbff698aa188cfd974656e161c27072a4f8f96021a8034",
    (7612, "fixed"): "c504dcb5cbec650155491a0258c1b608c64718096a9002c87db759375d3218c2",
    (7612, "varying"): "9a7c91213cc1186ae5f1ca5c53ba27f0ebe999dc8722c593c6baee6b5b6f910e",
    (7613, "original"): "69bb3609f453ab3b1d9e8be32a6f84718caaf10f7b96ceed4b94d11c1d51b290",
    (7613, "fixed"): "eb99b9ecf6f45971d6b3b2b0beb89a8e941cbdf46a91ebb7e1553c8be8fdb987",
    (7613, "varying"): "98bb0492ca46a3d5e56ad48f3849533b26bcee117aa0b1fe33fdc70e88667273",
    (7614, "original"): "4c4cb7dab8f7264e7ffac9933b6a1c7258e57c1ff3678e264119408618cfb904",
    (7614, "fixed"): "10ecf9822c9e034d91af864589857a244ab1588f7f771e55208aed68434e058e",
    (7614, "varying"): "017383e21fac32f29f2ec751d5d71cf8f06ddec972f095d8f7921eeea3619b53",
}


def schedule():
    return tuple(product((245760,), SEEDS, ARMS))


def operation_mask(call, mode):
    """Return a label-free filter using only key and operation labels on the input."""
    check(mode in OP and call.ops in PROGRAMS, "Bad operation filter")
    second = 12+call.ops[1]
    check(len(call.table) == 2*len(KEYS) and
          {r[:2] for r in call.table} == set(product(KEYS, (12, 13))), "Missing record")
    return tuple(mode == "any" or ((r[1] == second) == (mode == "asked")) for r in call.table)


def tests():
    """Change one axis at a time. The other two are fixed in each triplet."""
    for i, axis in enumerate(AXES):
        for job in CONDITIONS:
            if job[i] == axis[0]:
                yield tuple("_".join(job[:i]+(a,)+job[i+1:]) for a in axis)


def faces():
    """Six cells per two-axis comparison, in order of increasing bit index.

    Bits 0 to 3 are baseline, left only, right only and both interventions.
    Bits 4 and 5 are both with the left or right control substituted.
    """
    for i, fixed in enumerate(AXES):
        for value in fixed:
            def name(a, b):
                parts = [z[v] for z, v in zip((x for x in AXES if x != fixed), (a, b), strict=True)]
                parts.insert(i, value)
                return "_".join(parts)
            yield value, tuple(name(*z) for z in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))


def booleans(x, n):
    """Accept the CPU Boolean vectors produced by the exchange grader."""
    flags = x.tolist() if hasattr(x, "tolist") else list(x)
    check(isinstance(flags, list) and len(flags) == n and all(type(v) is bool for v in flags),
          "Invalid outcome vector")
    return {i for i, hit in enumerate(flags) if hit}


def histogram(sets, n):
    """Return 64 aggregate counts. Bin 8 passes both and fails the five alternatives."""
    selected = [0]*n
    for i, hits in enumerate(sets):
        for idx in hits:
            selected[idx] += 1 << i
    out = [0]*64
    for code in selected:
        out[code] += 1
    return out


def summarize(hits, n=576):
    """Same-start transitions and joint successes. Never serialize individual masks."""
    check(set(hits) == set(CELLS) and type(n) is int and n > 0, "Incomplete trial")
    sets = {}
    for name, programs in hits.items():
        check(set(programs) == set(NAMES), "Missing program")
        for p, vectors in programs.items():
            check(set(vectors) == set(CRITERIA), "Wrong outcomes")
            for k, v in vectors.items():
                sets[name, p, k] = booleans(v, n)
            check(sets[name, p, "strict"] <= sets[name, p, "exact"], "Strict without original")
    changes, patterns = {}, {}
    for base, target, negative in tests():
        for other in (base, negative):
            trials = changes[other+"_to_"+target] = {}
            for p, k in product(NAMES, CRITERIA):
                a, b = sets[other, p, k], sets[target, p, k]
                trials.setdefault(p, {})[k] = dict(kept=len(a & b), lost=len(a-b), gained=len(b-a))
    for fixed, names in faces():
        trials = patterns[fixed] = {}
        for p, k in product(NAMES, CRITERIA):
            trials.setdefault(p, {})[k] = histogram([sets[name, p, k] for name in names], n)
    return changes, patterns
