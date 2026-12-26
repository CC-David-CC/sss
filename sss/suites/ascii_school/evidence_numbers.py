"""Arithmetic stories and count lists with four competing owners per question."""

from random import Random

from .number_stories import RESERVED

NAMES = ("sam", "mia", "kim", "tom")
VIEWS = ("original", "query", "value", "distractor", "order")


def solve(fields):
    if fields[0] == "has":
        a, b = int(fields[1]), int(fields[4])
        if fields[3] == "gets":
            return a+b
        if fields[3] == "gives":
            return a-b
        raise ValueError("Unknown action")
    if set(fields) - {"red", "blue", "green"}:
        raise ValueError("Invalid list")
    return fields.count("red")


def payload(kind, rng, forbidden):
    for _ in range(500):
        if kind == "count":
            n = rng.randrange(7)
            words = ["red"]*n + rng.choices(["blue", "green"], k=6-n)
            rng.shuffle(words)
        elif kind == "story":
            a, b = rng.randint(1, 9), rng.randint(1, 9)
            if tuple(sorted((a, b))) in RESERVED:
                continue
            if rng.randrange(2):
                words = ["has", str(a), "balls", "gets", str(b), "more"]
            else:
                words = ["has", str(max(a, b)), "balls", "gives", str(min(a, b)), "away"]
        else:
            raise ValueError("Unknown task")
        if solve(words) not in forbidden:
            return tuple(words)
    raise ValueError("Cannot construct distractors")


def example(kind, name, rows):
    target, = [i for i, (key, _) in enumerate(rows) if key == name]
    values = [solve(row) for _, row in rows]
    if len(set(values)) != 4:
        raise ValueError("Uninformative wrong row")
    return dict(kind=kind, owner=name, rows=tuple(rows), support=target, answer=values[target])


def family(rng, kind, index, edited):
    names = list(NAMES)
    rng.shuffle(names)
    rows = []
    used = set()
    for name in names:
        fact = payload(kind, rng, used)
        used.add(solve(fact))
        rows.append((name, fact))
    i = index % 4
    j = (i+rng.randrange(1, 4)) % 4
    original = example(kind, names[i], rows)
    if not edited:
        return (original,)

    def change(k):
        copy = rows.copy()
        copy[k] = (names[k], payload(kind, rng, used))
        return example(kind, names[i], copy)

    return (original, example(kind, names[j], rows), change(i), change(j),
            example(kind, names[i], rows[1:]+rows[:1]))


def panels(n=768, groups=24):
    if n % 8 or groups % 4 or min(n, groups) < 1:
        raise ValueError("Use balanced blocks")
    practice, dev = [], []
    seen = set()
    for split in ("practice", "development"):
        for kind in ("story", "count"):
            rng = Random(f"evidence-numbers-v1/{kind}/{split}")
            for i in range(n//2 if split == "practice" else groups):
                for _ in range(100):
                    items = family(rng, kind, i, split != "practice")
                    keys = {tuple(sorted(e["rows"])) for e in items}
                    if seen.isdisjoint(keys):
                        break
                else:
                    raise ValueError("Repeated scene")
                seen.update(keys)
                (practice if split == "practice" else dev).extend(items)
    return practice, dev
