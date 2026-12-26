"""Cross a request change with a fresh codebook, preserving the row correspondence."""

from random import Random

from .structured_teaching import Example, PAYLOAD, VALUES

ARMS = ("free", "sham", "same", "cross", "request", "offset", "four")
DONOR = dict(free=0, sham=0, same=2, cross=3, request=1, offset=3, four=3)


def codebook(index):
    rng = Random(f"crossing-1/{index}")
    for _ in range(100):
        code = rng.sample(range(VALUES), VALUES)
        if all(i != n for i, n in enumerate(code)):
            return tuple(PAYLOAD+n for n in code)
    raise ValueError("No derangement")


def family(group, index):
    code = codebook(index)
    original = group["original"]
    if sorted(original.rows) != sorted(group["order"].rows):
        raise ValueError("Changed order control")
    for edit in ("key", "relation"):
        other = group[edit]
        if (other.rows != original.rows or other.value == original.value
                or tuple(a != b for a, b in zip(original.query, other.query, strict=True))
                != (edit == "key", edit == "relation")):
            raise ValueError("Changed request control")
        for name in ("original", "order"):
            rows = group[name].rows
            altered = tuple((s, r, d, code[v-PAYLOAD]) for s, r, d, v in rows)
            for table in (rows, altered):
                for source in (original, other):
                    value, = [v for s, r, _, v in table if (s, r) == source.query]
                    expected = source.value if table == rows else code[source.value-PAYLOAD]
                    if value != expected:
                        raise ValueError("Scan mismatch")
                    yield Example(source.query, table, value)
