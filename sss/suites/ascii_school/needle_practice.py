"""Paired practice only. Preserve source IDs separately for matching and audit."""

from .chat import text
from .exercises import one
from .residual_report import require
from .school import verify


def reposition(row, index):
    require(
        type(index) is int and index >= 0 and row["skill"] == "needle",
        "Invalid needle index",
    )
    verify(row)
    prompt, answer = map(text, row["items"])
    if answer == "MISSING":
        return row
    head, *lines, pad, question = prompt.split("\n")
    key = question.split()[1][:-1]
    (i,) = [i for i, s in enumerate(lines) if s.startswith(key + "=")]
    neighbors = [
        j
        for j in (i - 1, i + 1)
        if 0 <= j < len(lines)
        and sum(a != b for a, b in zip(key, lines[j][:9], strict=True)) == 1
    ]
    require(len(neighbors) == 1, "Expected one adjacent confusable key")
    j = neighbors[0]
    n = len(lines)
    pos = index % n
    # Preserve orientation except at boundaries where it cannot fit.
    near = pos + (1 if pos == 0 or (pos < n - 1 and j > i) else -1)
    others = iter(line for k, line in enumerate(lines) if k not in (i, j))
    moved = [
        lines[i] if k == pos else lines[j] if k == near else next(others)
        for k in range(n)
    ]
    new_prompt = "\n".join([head, *moved, pad, question])
    require(
        sorted(lines) == sorted(moved) and len(new_prompt) == len(prompt),
        "Content changed",
    )
    item = one("needle", new_prompt, answer)
    item.update(context=row["context"], pair=row["pair"], position=pos + 1)
    verify(item)
    return item


def query_pair(left, right, keep, excluded):
    """Replace a practice value swap by a single query edit, keeping both labels."""
    require(type(keep) is int and keep in (0, 1), "Invalid table choice")
    rows = [left, right]
    a, b = rows[keep], rows[1 - keep]
    require(
        a["skill"] == b["skill"] == "needle"
        and a["pair"] == b["pair"]
        and a["context"] == b["context"] == 512,
        "Need a matched practice pair",
    )
    before = [verify(r) for r in rows]
    prompt, answer = map(text, a["items"])
    other, label = map(text, b["items"])
    head, *lines, pad, question = prompt.split("\n")
    hdr, *alt, tail, q = other.split("\n")
    require(
        (head, pad, question) == (hdr, tail, q)
        and len(lines) == len(alt) == 14
        and answer != label
        and "MISSING" not in (answer, label),
        "Wrong variant",
    )
    key = question.split()[1][:-1]
    i = lines.index(key + "=" + answer)
    (j,) = [p for p, line in enumerate(lines) if line.endswith("=" + label)]
    near = lines[j][:9]
    expected = lines.copy()
    expected[i], expected[j] = key + "=" + label, near + "=" + answer
    require(
        abs(i - j) == 1
        and expected == alt
        and sum(x != y for x, y in zip(key, near, strict=True)) == 1,
        "Unmatched swap",
    )
    changed = prompt.removesuffix(question) + question.replace(key, near)
    new = one("needle", changed, label)
    new.update(context=512, pair=a["pair"], position=j + 1)
    rows[1 - keep] = new
    for r, (ids, mask) in zip(rows, before, strict=True):
        x, m = verify(r)
        require(
            r["id"] not in excluded
            and mask == m
            and ids[mask.index(1) :] == x[m.index(1) :],
            "Overlap or label mismatch",
        )
    return tuple(rows)


def variants(lessons, frozen, mode):
    """Return the source-to-treatment mapping and a common fresh exclusion set."""
    from collections import defaultdict

    from sss.records import digest

    from .interventions import NEEDLE

    require(mode in NEEDLE, "Unknown needle comparison")
    groups = defaultdict(list)
    original = set()
    for k, v in lessons.items():
        row = v["row"]
        original.add(row["id"])
        if v["skill_id"] == "ascii.needle" and row["position"] != "absent":
            require(k == digest(v), "Wrong source lesson")
            groups[row["pair"]].append(k)
    require(groups and not original & frozen, "Overlapping source bank")
    seen = set()
    remap = {}
    extra = {}
    for pair, keys in sorted(groups.items()):
        require(len(keys) == 2, "Broken needle pair")
        keys = sorted(keys)
        source = [lessons[k]["row"] for k in keys]
        keep = int(digest(["needle-anchor-v1", pair]), 16) % 2
        changed = query_pair(*source, keep, frozen)
        for k, row in zip(keys, changed, strict=True):
            if row["id"] == lessons[k]["row"]["id"]:
                continue
            require(
                row["id"] not in original and row["id"] not in seen, "Repeated query"
            )
            seen.add(row["id"])
            if mode == "needle-query":
                v = {**lessons[k], "row": row}
                remap[k] = digest(v)
                extra[remap[k]] = v
    return remap, extra, seen
