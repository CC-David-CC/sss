"""Conflicting candidate fields. A query selects by agreement with an entity tag."""

from random import Random

from sss.records import digest
from .dnpa_fields import record
from .dnpa_pairs import contrasts
from .dnpa_readers import reader_panels

ARMS = ("ready", "exact", "semantic", "shuffle", "uniform", "query")
STEPS = (0, 8, 16, 24, 32, 48)
SEEDS = (6201, 6202, 6203)
BUDGETS = ("balanced", "skew")


def binding_data(splits, *, forecast=False, recurrent=False):
    data = {}
    for split, tables in reader_panels(binding=True, forecast=forecast, recurrent=recurrent).items():
        if split not in splits:
            continue
        parts = {}
        for i, t in enumerate(tables):
            stream = "forecast-v1" if forecast else "binding-v1"
            if recurrent:
                stream = "recurrent-v1"
            rng = Random(f"{stream}/{split}/{i}")
            nodes = sorted({s for s, _, _ in t.facts})
            n = len(nodes)
            values = rng.sample(range(256), 3*n)
            maps = [dict(zip(nodes, values[j*n:(j+1)*n])) for j in range(3)]
            tags = dict(zip(nodes, rng.sample([0, 1]*(n//2), n)))
            # Balance base tags without changing any facts or exposing schedule position.
            end = t.answer(t.paths[0])
            desired = (i//6) % 2
            if tags[end] != desired:
                other = rng.choice([x for x in nodes if tags[x] == desired])
                tags[other], tags[end] = tags[end], tags[other]
            cases = {"original": (t, None)}
            if split != "practice":
                cases.update(contrasts(t, i))
            for k, (table, inverse) in cases.items():
                r = record(table, maps, inverse)
                dest = table.answer(table.paths[0])
                r["tags"] = [tags[inverse[d] if inverse else d] for _, _, d in table.facts]
                r["oracle_tag"] = tags[inverse[dest] if inverse else dest]
                if r["tags"][table.trace(table.paths[0])[-1]] != r["oracle_tag"]:
                    raise ValueError("Wrong entity tag")
                if k == "original":
                    base = r
                else:
                    for q in (0, 1):
                        def answer(row):
                            return row["targets"][1 + (q ^ row["oracle_tag"])]
                        if (answer(r) != answer(base)) != (k in ("key", "relation", "needed")):
                            raise ValueError("Invalid contrast")
                parts.setdefault(k, []).append(r)
        data[split] = parts
    return data, {k: digest(v) for k, v in data.items()}


def schedule(seed, budget):
    if budget not in BUDGETS:
        raise ValueError("Unknown budget")
    rng = Random(f"binding-order/{seed}")
    pools = [[i for i in range(1536) if (i//6) % 2 == t] for t in (0, 1)]
    for pool in pools:
        rng.shuffle(pool)
    out = []
    for step in range(48):
        a = 8 if budget == "balanced" else (12 if step < 24 else 4)
        order, query = [], []
        for _ in range(2):
            tags = [0, 1]*8
            rng.shuffle(tags)
            ids = [pools[t].pop() for t in tags]
            order.extend(ids)
            assignments = [[0]*(a//2)+[1]*(8-a//2) for _ in range(2)]
            for x in assignments:
                rng.shuffle(x)
            query.extend(t ^ assignments[t].pop() for t in tags)
        permutation = rng.sample(range(16), 16)
        out.append(dict(order=order, query=query, permutation=permutation))
    return out
