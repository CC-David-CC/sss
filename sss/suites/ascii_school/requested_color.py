"""Change the requested color while holding the selected list fixed."""

from random import Random
from .evidence_numbers import family, panels

COLORS = ("red", "blue", "green")
TOTALS = ((0, 1, 5), (0, 2, 4), (1, 2, 3))


def ask(row, color):
    if row["kind"] != "count" or color not in COLORS:
        raise ValueError("Expected a color question")
    contents = dict(row["rows"])[row["owner"]]
    return dict(row, color=color, answer=contents.count(color))


def questions():
    # Exclude every training and development board, even after row permutation.
    used = {tuple(sorted(e["rows"])) for part in panels() for e in part}
    rng = Random("sss-color-query-v1")
    test = []
    for i in range(48):
        for _ in range(2000):
            row, = family(rng, "count", i, False)
            key = tuple(sorted(row["rows"]))
            version = [ask(row, color) for color in COLORS]
            if key not in used and tuple(sorted(v["answer"] for v in version)) == TOTALS[i % 3]:
                used.add(key)
                test.extend(version)
                break
        else:
            raise ValueError("Color panel exhaustion")
    return test


def schedule(order, seed):
    # Start at a random offset per list and cycle through all three requests.
    seen = {}
    rng = Random(f"sss-color-v1/{seed}")
    for _, count in order:
        choices = []
        for i in count:
            if i not in seen:
                seen[i] = rng.randrange(3)
            choices.append(seen[i])
            seen[i] = (seen[i]+1) % 3
        yield choices
