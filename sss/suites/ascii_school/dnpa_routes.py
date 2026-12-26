"""Matched packet routing sets with separately generated four/five-hop queries."""

from random import Random
from .dnpa_pairs import Table, panels, table
from .dnpa_generalization import family, independent_panels


def routing_panels():
    seen = set()
    for previous in (panels(), independent_panels()):
        for name, rows in previous.items():
            for i, item in enumerate(rows):
                seen.update(family(item, i, name != "practice"))
    result = {}
    for split, size in (("practice", 1536), ("validation", 192), ("heldout", 192), ("long", 192)):
        rows = []
        for i in range(size):
            for attempt in range(100):
                if split == "long":
                    base = table("heldout", 25536 + i, attempt)
                    rng = Random(f"long-path-v1/{i}/{attempt}")
                    degree = 2 + i % 2
                    prefix = tuple(rng.randrange(degree) for _ in range(3 + (i // 2) % 2))
                    paths = tuple(prefix + (r,) for r in rng.sample(range(degree), 2))
                    item = Table(base.facts, base.start, paths)
                else:
                    item = table(split, 24000 + i, attempt)
                trace = item.trace(item.paths[0])
                if split != "practice" and trace[-1] in trace[:-1]:
                    continue
                try:
                    keys = family(item, i, split != "practice")
                except ValueError as exc:
                    if str(exc) == "No degree-preserving swap":
                        continue
                    raise
                if seen.isdisjoint(keys):
                    break
            else:
                raise ValueError("No independent route family")
            if len({item.answer(p) for p in item.paths}) != 2:
                raise ValueError("Uninformative queries")
            seen.update(keys)
            rows.append(item)
        result[split] = tuple(rows)
    return result
