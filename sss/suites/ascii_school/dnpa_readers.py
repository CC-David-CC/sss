"""New overlapping two-reader graph families for the mixed-credit study."""

from .dnpa_generalization import family
from .dnpa_pairs import table
from .dnpa_routes import routing_panels


def reader_panels(*, next_wave=False, binding=False, forecast=False, recurrent=False,
                  compose=False, interference=False, sharing=False, exposure=False):
    sharing = sharing or exposure
    interference = interference or sharing
    compose = compose or interference
    seen = set()
    # Include the prior studies even when an edited graph is the only collision.
    from .dnpa_generalization import independent_panels
    from .dnpa_pairs import panels
    for prior in (panels(), independent_panels(), routing_panels()):
        for split, rows in prior.items():
            for i, row in enumerate(rows):
                seen.update(family(row, i, split != "practice"))
    previous = fresh(seen, 36000)
    if binding or forecast or recurrent or compose:
        fresh(seen, 48000)
        bound = fresh(seen, 60000)
        if recurrent or compose:
            fresh(seen, 72000)
            if compose:
                fresh(seen, 84000)
                if interference:
                    fresh(seen, 96000)
                    if sharing:
                        fresh(seen, 108000)
                        if exposure:
                            fresh(seen, 120000)
                            return fresh(seen, 132000)
                        return fresh(seen, 120000)
                    return fresh(seen, 108000)
                return fresh(seen, 96000)
            return fresh(seen, 84000)
        return fresh(seen, 72000) if forecast else bound
    return fresh(seen, 48000) if next_wave else previous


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
