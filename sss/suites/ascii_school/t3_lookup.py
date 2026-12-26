"""Six-value lookup interventions for the scratch T=3 endpoint diagnostic."""

from .chat import LOOK
from .exercises import SYMBOLS, labels, one, rand, word
from .school import verify

CASES = ("base", "key", "needed", "order", "ids", "irrelevant")


def lookup_panel(split, tools):
    if split not in ("validation", "heldout"):
        raise ValueError("Unknown diagnostic panel")
    out = []
    for i in range(6 if split == "validation" else 18):
        rng = rand(f"t3-lookup-v1/{split}/{i}")
        keys = labels(rng, 12)
        values = [x + word(rng, 5, SYMBOLS) for x in rng.sample(SYMBOLS, 6)]
        pos = i % 6
        other = (pos + 1 + i//6) % 6
        order = list(range(6))
        avoid = [j for j in order if j not in (pos, other)]
        a,b = rng.sample(avoid, 2)
        def swapped(x, y):
            v = values.copy()
            v[x], v[y] = v[y], v[x]
            return v

        def make(index=pos, ids=keys, payload=values, layout=order):
            prompt = f"Read the value next to {ids[index]}. Give it exactly.\n"
            prompt += "\n".join(ids[j]+"="+payload[j] for j in layout)
            return verify(one("lookup", prompt, payload[index], [LOOK] if tools else []))
        shift = rng.randrange(1, 6)
        cases = [make(), make(other), make(payload=swapped(pos,other)),
                 make(layout=order[shift:]+order[:shift]), make(ids=keys[6:]),
                 make(payload=swapped(a,b))]
        for name, (tokens, mask) in zip(CASES, cases, strict=True):
            if (mask.index(1) != len(tokens)-7 or sum(mask) != 7
                    or (tokens[-7:] != cases[0][0][-7:]) != (name in ("key","needed"))):
                raise ValueError("Incorrect lookup pair")
        out.extend(cases)
    if len({len(t) for t,_ in out}) != 1:
        raise ValueError("Length mismatch")
    return out
