"""Validate the human-readable SSS study register for offline use."""

from collections import Counter

SECTIONS = ("Matter", "Geometry", "Dynamics", "Knowledge", "Agency")
EVIDENCE = ("Planned", "CPU", "Archive", "P4", "RTX")
FIELDS = (
    "id",
    "section",
    "category",
    "hypothesis",
    "test",
    "check",
    "related",
    "evidence",
)


def parse(source):
    rows = []
    group = None
    for line in source.splitlines():
        if line.startswith("## "):
            group = line[3:]
        if not line.startswith("|") or line.startswith(("| ID ", "| ---")):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not line.endswith("|") or not all(cells) or not group:
            raise ValueError("Incomplete research category")
        row = dict(zip(FIELDS, cells, strict=True))
        row["id"] = int(row["id"])
        row["origin"] = group
        if row["section"] not in SECTIONS or row["evidence"] not in EVIDENCE:
            raise ValueError("Unknown section or evidence class")
        rows.append(row)
    if [r["id"] for r in rows] != [*range(1, 87), *range(92, 101)]:
        raise ValueError("Expected one ordered entry per research category")
    names = Counter(r["category"].casefold() for r in rows)
    if max(names.values()) != 1 or {r["section"] for r in rows} != set(SECTIONS):
        raise ValueError("Duplicate name or missing section")
    for r in rows:
        links = [int(i) for i in r["related"].split(",")]
        if (
            r["id"] in links
            or len(set(links)) != len(links)
            or not set(links) <= {entry["id"] for entry in rows}
        ):
            raise ValueError("Invalid link between research categories")
    return rows
