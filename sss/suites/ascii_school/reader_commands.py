"""A controller maps two symbols, two commands and a role to one relation."""

from itertools import product

MODES = tuple(product(range(2), repeat=2))
EXAMPLES = tuple(product(MODES, range(12), range(12)))
PRACTICE = EXAMPLES[:432]
FOILS = ("never", "always", "inverted", "memorized")
SEEDS = (7641, 7642, 7643)
ARMS = ("joint", "local", "blind", "shift")
STEPS = (0, 8, 32, 128, 256)


def answer(command, x, y):
    a, b = command
    return a*(y % 2), 1-b*(x % 2)


def fixed(kind):
    if kind not in ("solver", *FOILS):
        raise ValueError("Unknown instruction source")
    memory = {case: answer(*case) for case in PRACTICE}
    out = []
    for c, x, y in EXAMPLES:
        if kind == "memorized":
            row = memory.get((c, x, y), (0, 1))
        else:
            row = answer({"never": (0, 0), "always": (1, 1)}.get(kind, c), x, y)
            if kind == "inverted":
                row = tuple(1-b for b in row)
        out.append(row)
    return tuple(out)


def pack(rows):
    if len(rows) != len(EXAMPLES) or any(tuple(row) not in MODES or any(type(x) is not int for x in row)
                                         for row in rows):
        raise ValueError("Bad controller predictions")
    return dict(zip(EXAMPLES, map(tuple, rows), strict=True))


def assess(rows):
    pred = pack(rows)
    truth = pack(fixed("solver"))
    result = {}
    for split, cases in (("practice", PRACTICE), ("withheld", EXAMPLES[432:])):
        result[split] = dict(both=sum(pred[k] == truth[k] for k in cases),
                             wrong=[sum(pred[k][j] != truth[k][j] for k in cases) for j in range(2)])
    edits = []
    for role in range(2):
        totals = {name: dict(n=0, both=0, flips=0, wrong_change=0)
                  for name in ("other", "active", "unchanged")}
        for (c, x, y), bit in product(EXAMPLES, range(2)):
            if c[bit]:
                continue
            changed = tuple(int(i == bit or v) for i, v in enumerate(c))
            a, b = (c, x, y), (changed, x, y)
            need = truth[a][role] != truth[b][role]
            flip = pred[a][role] != pred[b][role]
            z = totals["other" if bit != role else "active" if need else "unchanged"]
            z["n"] += 1
            z["both"] += pred[a][role] == truth[a][role] and pred[b][role] == truth[b][role]
            z["flips"] += flip
            z["wrong_change"] += flip != need
        edits.append(totals)
    return dict(result, edits=edits)
