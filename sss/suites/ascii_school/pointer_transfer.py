"""Extra-depth challenge with no input-format changes. Assessment only."""

from itertools import permutations
from .pointer_steps import VERSION, KEYS, walk
from .chat import transcript
from .exercises import one, rand
from .residual_report import require


def challenge(long):
    require(type(long) is int and long in (4, 5), "Only asymmetric chains")
    r = rand(VERSION + "/extra/" + str(long))
    samples = r.sample(list(permutations(KEYS)), 72)
    result = []
    for g in samples:
        table = {}
        for chain, end in zip(
            (g[:long], g[long:]), r.sample(KEYS.lower(), 2), strict=True
        ):
            table.update(zip(chain, chain[1:] + (end,), strict=True))
        s = "".join(table[k] for k in KEYS)
        for k in KEYS:
            path = walk(s, k)
            row = one("pointer_steps", f"{KEYS}={s}?{k}", path[-1])
            result.append((row["id"], transcript(row), len(path)))
    require(len(set(t[0] for t in result)) == 432, "Repeated challenge")
    return result


def compare(rows, learned):
    def counts(group):
        d = dict(total=len(group), exact=sum(r["exact"] for r in group))
        if learned:
            proper = [r for r in group if r["oracle"] == r["path"]]
            on_time = [
                r
                for r in group
                if len(r["oracle"]) == r["passes"] and r["path"][-1].islower()
            ]
            d.update(
                continued_beyond_three=sum(r["passes"] > 3 for r in group),
                on_time=len(on_time),
                joint=sum(r["exact"] for r in on_time),
                path_correct=len(proper),
                path_and_answer=sum(r["exact"] for r in proper),
                timeout=sum(r["path"][-1].isupper() for r in group),
            )
        return d

    depths = sorted(set(len(r["oracle"]) for r in rows))
    return dict(
        counts(rows),
        by_hop={
            str(k): counts([r for r in rows if len(r["oracle"]) == k]) for k in depths
        },
    )
