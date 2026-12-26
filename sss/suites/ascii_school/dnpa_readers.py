"""New overlapping two-reader graph families for the mixed-credit study."""

from .dnpa_generalization import family
from .dnpa_pairs import table
from .dnpa_routes import routing_panels


def reader_panels(*, next_wave=False, binding=False, forecast=False, recurrent=False,
                  compose=False, interference=False, sharing=False, exposure=False, quota=False):
    seen = set()
    # Include the prior studies even when an edited graph is the only collision.
    from .dnpa_generalization import independent_panels
    from .dnpa_pairs import panels
    for prior in (panels(), independent_panels(), routing_panels()):
        for split, rows in prior.items():
            for i, row in enumerate(rows):
                seen.update(family(row, i, split != "practice"))
    # Visit all earlier waves in order so edited families remain disjoint.
    waves = (True, next_wave, binding, forecast, recurrent, compose, interference, sharing, exposure, quota)
    last = max(i for i, enabled in enumerate(waves) if enabled)
    for i in range(last):
        fresh(seen, 36000 + 12000*i)
    return fresh(seen, 36000 + 12000*last)


def fresh(seen, offset):
    out = {}
    for split, n in (("practice", 1536), ("validation", 192), ("heldout", 192)):
        rows = []
        for i in range(n):
            for attempt in range(100):
                item = table(split, offset + i, attempt)
                trace = item.trace(item.paths[0])
                if split != "practice" and trace[-1] in trace[:-1]:
                    continue
                try:
                    keys = family(item, i, split != "practice")
                except ValueError as exc:
                    if str(exc) == "No degree-preserving swap":
                        continue
                    raise
                if keys.isdisjoint(seen):
                    break
            else:
                raise ValueError("Reader graph collision budget exhausted")
            if len({item.answer(p) for p in item.paths}) != 2:
                raise ValueError("Reader requests must differ")
            seen.update(keys)
            rows.append(item)
        out[split] = tuple(rows)
    return out
