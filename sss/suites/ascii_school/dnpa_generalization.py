"""Disjoint second-wave panels for the fixed-route credit study."""

from dataclasses import astuple

from sss.records import digest
from .dnpa_pairs import contrasts, panels, table


def family(item, index, edits):
    keys = {item.topology()}
    if edits:
        pairs = contrasts(item, index)
        keys.update(pairs[k][0].topology() for k in ("needed", "irrelevant"))
    return keys


def independent_panels():
    seen = set()
    for split, rows in panels().items():
        for i, item in enumerate(rows):
            seen.update(family(item, i, split != "practice"))
    result = {}
    for split, count in (("practice", 1536), ("calibration", 192), ("validation", 192),
                         ("heldout", 192)):
        rows = []
        for i in range(count):
            source = "practice" if split == "calibration" else split
            index = (13536 if split == "calibration" else 12000) + i
            for attempt in range(100):
                item = table(source, index, attempt)
                # An edit of the last edge must leave every prefix read intact.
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
                raise ValueError("Exceeded graph collision budget")
            if len({item.answer(p) for p in item.paths}) != 2:
                raise ValueError("Paired queries must have different answers")
            rows.append(item)
            seen.update(keys)
        result[split] = tuple(rows)
    return result


def panel_ids(groups):
    return {key: digest([astuple(row) for row in rows]) for key, rows in groups.items()}
