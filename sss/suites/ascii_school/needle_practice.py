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
