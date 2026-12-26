"""Schedule two simultaneous requests using frozen controller decisions."""

from collections import Counter
from itertools import product

from .reader_commands import MODES
from .reader_fanout import KEYS, N, PAIRS, expected, score

PAIRS_TO_RUN = (("repeat", "packet_route"), ("packet_route", "repeat"),
                ("repeat", "repeat"), ("packet_route", "packet_route"),
                ("new", "packet_route"), ("packet_route", "new"))


def targets(cases, truth):
    """Switch each output independently, using verified single-task solutions."""
    static, cross = [expected(cases, truth, enabled) for enabled in (False, True)]
    gold = {}
    for bits in MODES:
        census = Counter()
        groups = []
        for i, (a, b) in enumerate(zip(static, cross, strict=True)):
            group = []
            for v, (left, right) in enumerate(zip(a, b, strict=True)):
                x, y, u, w = left
                z = x, y, right[2] if bits[0] else u, right[3] if bits[1] else w
                if v:
                    wanted = (v == 1, v == 2, v == 1 or v == 2 and bits[0], v == 2 or v == 1 and bits[1])
                    if tuple(int(s != t) for s, t in zip(z, group[0])) != wanted:
                        raise ValueError("Wrong command dependency")
                group.append(z)
                for role, symbol in enumerate(z):
                    census[i//PAIRS, v, role, symbol] += 1
            groups.append(tuple(group))
        if len(groups) != N or any(census[idx] != 48 for idx in product(range(12), range(8), range(4), KEYS)):
            raise ValueError("Unbalanced command task")
        gold[bits] = groups
    return gold


def schedule(source, receiver, decisions, bits):
    groups = []
    for group in source:
        responses = []
        for g, order, x, y, _, _ in group:
            if x is None or y is None:
                responses.append((x, y, None, None))
            else:
                a, b = decisions[bits, x, y]
                responses.append((x, y, receiver[g+2, order, a, x], receiver[g+3, order, b, y]))
        groups.append(tuple(responses))
    return groups


def evaluate(source, receiver, policy, gold):
    scores = {}
    complete = [True]*N
    for command in MODES:
        outputs = schedule(source, receiver, policy, command)
        key = "".join(map(str, command))
        scores[key] = score(outputs, gold[command])
        complete = [ok and p == q for ok, p, q in zip(complete, outputs, gold[command], strict=True)]
    return dict(commands=scores, strict=sum(complete),
                quartets=[sum(complete[i:i+PAIRS]) for i in range(0, N, PAIRS)])
