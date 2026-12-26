"""Selection calibration. Each visible record can answer a different query."""

from random import Random

from .dnpa_pairs import Table
from .structured_teaching import Example, RELEVANT, VALUES


def check(item):
    # Replay a second executor on the displayed facts, including edited bindings.
    graph = Table(tuple((s, rel-12, d) for s, rel, d, _ in item.rows),
                  item.query[0], ((item.query[1]-12,),))
    payload = {d: y for _, _, d, y in item.rows}
    if (len(payload) != len(item.rows) or len(set(payload.values())) != len(item.rows)
            or payload[graph.answer(graph.paths[0])] != item.value):
        raise ValueError("Ambiguous or incorrect selection")
    item.support()


def selection(item, index, practice):
    rng = Random(f"selection-v1/{index}/{practice}")
    src, rel = item.query
    candidates = sorted({r[0] for r in item.rows if r[0] != src})
    rng.shuffle(candidates)
    for other in candidates:
        rows = [r for r in item.rows if r[0] in (src, other)]
        if len({r[2] for r in rows}) == 4:
            break
    else:
        raise ValueError("No complete two-key panel")
    rng.shuffle(rows)
    i = next(j for j, r in enumerate(rows) if r[:2] == item.query)
    position = item.support() % 4
    rows[i], rows[position] = rows[position], rows[i]
    rows = tuple(rows)
    original = Example(item.query, rows, item.value)
    check(original)
    result = {"original": original}
    if practice:
        return result

    def add(name, query, facts):
        value, = (r[3] for r in facts if r[:2] == query)
        variant = Example(query, tuple(facts), value)
        check(variant)
        if variant == original or (value != item.value) != (name in RELEVANT):
            raise ValueError("Invalid causal pair")
        result[name] = variant

    def exchange(first, second):
        a, b = rows[first], rows[second]
        facts = list(rows)
        facts[first], facts[second] = a[:2]+b[2:], b[:2]+a[2:]
        return facts

    add("key", (other, rel), rows)
    add("relation", (src, rel ^ 1), rows)
    distractors = [j for j in range(4) if j != position]
    rng.shuffle(distractors)
    add("needed", item.query, exchange(position, distractors[0]))
    add("irrelevant", item.query, exchange(*distractors[1:]))
    add("order", item.query, rows[1:]+rows[:1])
    other_query = other, rel ^ 1
    j = next(j for j, r in enumerate(rows) if r[:2] == other_query)
    add("alternative", other_query, exchange(position, j))
    amount = rng.randrange(1, VALUES)

    def rename(v):
        return (v+amount) % VALUES

    add("ids", (rename(src), rel), [(rename(s), r, rename(d), v) for s, r, d, v in rows])
    return result


def restrict(groups):
    return {split: [selection(g["original"], i, split == "practice") for i, g in enumerate(rows)]
            for split, rows in groups.items()}
