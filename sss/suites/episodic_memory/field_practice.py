"""Continue practice with the same first retrieval and two different second fields."""

from collections import Counter
from dataclasses import replace
from itertools import islice

from .algebra import MODES, Memory
from .game import demonstrate, practice
from .lexicon import LABEL, packed, prompt
from .second_call import rename_parent
from .worlds import SCHEMAS, tasks, world

ARMS = ("ordinary", "apart", "together")
VERSION = "second-field-1"
UPDATES = 12288
BATCH = 8
BLOCK = 8
BASE = 1000000
BANK = 2000000
PANELS = ("fresh", "wording", "schema")


def pair(w, template=None, *, long=False):
    """Return two verified traces on exactly the same event, separated by one word."""
    text = template or next(t for t in tasks(w) if t.skill == "follow")
    question = (
        f"follow parent of event {text.arg} for text"
        if long
        else f"read parent id then its text for event {text.arg}"
    )
    q = "schema " + " ".join(SCHEMAS[w.schema]) + " . " + question + " ?"
    if template is None and text.prompt != q:
        raise ValueError("Original text template changed")
    text = replace(text, prompt=q)
    actor = replace(text, skill="follow_actor", prompt=q.replace(" text", " actor"))
    if sum(x != y for x, y in zip(prompt(text), prompt(actor), strict=True)) != 1:
        raise ValueError("Need a single-word contrast")
    with Memory(w) as db:
        a, b = (demonstrate(w, t, db) for t in (text, actor))
    if (
        a.steps[0] != b.steps[0]
        or a.steps[0][0].op != "link"
        or (a.steps[1][0].op, b.steps[1][0].op) != ("read", "actor")
        or a.steps[1][0].arg != b.steps[1][0].arg
        or a.answer == b.answer
    ):
        raise ValueError("Unmatched records")
    return a, b


def blocks(updates=UPDATES):
    """At each index the first six traces are shared. Only the last two slots change."""
    if type(updates) is not int or not BLOCK <= updates <= UPDATES or updates % BLOCK:
        raise ValueError("Incomplete update block")
    ordinary = practice(BASE, BASE + updates * BATCH)
    for start in range(0, updates, BLOCK):
        extra = [pair(world("practice", BANK + start + j)) for j in range(BLOCK)]
        for j, (text, actor) in enumerate(extra):
            batch = tuple(islice(ordinary, BATCH))
            far = extra[(j + BLOCK // 2) % BLOCK][1]
            if len(batch) != BATCH or far.schema != actor.schema:
                raise ValueError("Mismatched batch")
            yield dict(
                ordinary=batch, together=(*batch[:-2], text, actor), apart=(*batch[:-2], text, far)
            )


def cost(rows):
    return (
        sum(map(len, rows)),
        sum(t >= LABEL for row in rows for t in row),
        (max(map(len, rows)) - 1) * BATCH,
    )


def encoded(updates, mode):
    """Require identical exposure counts per update and identical bytes per eight updates."""
    if mode not in MODES:
        raise ValueError("Unknown representation")
    delta = Counter()
    for j, batch in enumerate(blocks(updates), 1):
        table = {k: tuple(tuple(packed(t, mode)) for t in batch[k]) for k in ARMS}
        if cost(table["apart"]) != cost(table["together"]):
            raise ValueError("Different token or padding budgets")
        delta.update(table["together"])
        delta.subtract(table["apart"])
        if j % BLOCK == 0:
            if any(delta.values()):
                raise ValueError("Different lesson multisets")
            delta.clear()
        yield table


def groups(panel="fresh", n=32):
    """Development only. Two questions about the same event crossed with an ID swap."""
    if panel not in PANELS or type(n) is not int or not 1 <= n <= 32:
        raise ValueError("Invalid field panel")
    for i in range(n):
        w = world("atomic", 100000 + i, seed=8423)
        task = next(t for t in tasks(w) if t.skill == "follow")
        if panel == "schema":
            w = replace(w, schema=2)
        text, actor = pair(w, task, long=panel == "wording")
        expected = tuple(rename_parent(w, t) for t in (text, actor))
        swap = {text.steps[1][0].arg: expected[0].steps[1][0].arg}
        swap.update({v: k for k, v in swap.items()})
        twin = replace(
            w,
            rows=tuple(
                r._replace(id=swap.get(r.id, r.id), parent=swap.get(r.parent, r.parent)) for r in w.rows
            ),
        )
        with Memory(twin) as db:
            changed = tuple(demonstrate(twin, t.task, db) for t in (text, actor))
        if changed != expected:
            raise ValueError("Incorrect database rename")
        yield ((w, text), (w, actor), (twin, changed[0]), (twin, changed[1]))


def aggregate(flags):
    """Count the same worlds, with no independence assumption for their four versions."""
    rows = list(flags)
    if not rows or any(
        len(row) != 4 or any(type(v) not in (bool, int) or v not in (0, 1) for v in row) for row in rows
    ):
        raise ValueError("Incomplete four-way groups")
    return dict(
        n=len(rows),
        text=sum(a and c for a, _, c, _ in rows),
        actor=sum(b and d for _, b, _, d in rows),
        original=sum(a and b for a, b, _, _ in rows),
        swapped=sum(c and d for _, _, c, d in rows),
        strict=sum(map(all, rows)),
        items=sum(map(sum, rows)),
    )


def revised(w, trace):
    """Change both retrievable values at the same parent without changing either action."""
    from .worlds import PEOPLE

    key = trace.steps[1][0].arg
    original = next(r for r in w.rows if r.id == key)
    words = original.content.split()
    if original.kind == "set":
        words[-1] = str(8000 + (int(words[-1]) - 8000 + 1) % 16)
    else:
        words[-1] = "ok" if words[-1] != "ok" else "done"
    patch = original._replace(
        content=" ".join(words), actor=PEOPLE[(PEOPLE.index(original.actor) + 1) % len(PEOPLE)]
    )
    changed = replace(w, rows=tuple(patch if r.id == key else r for r in w.rows))
    with Memory(changed) as db:
        variant = demonstrate(changed, trace.task, db)
    if (
        variant.steps[0] != trace.steps[0]
        or variant.steps[1][0] != trace.steps[1][0]
        or trace.answer == variant.answer
    ):
        raise ValueError("Changed retrieval operation or identical answer")
    return changed, variant


def changed_groups(n=32):
    """Cross each field request with an update to what that record actually says."""
    for original, actor, _, _ in groups("fresh", n):
        text2, actor2 = revised(*original), revised(*actor)
        if text2[0] != actor2[0]:
            raise ValueError("Conflicting value edit")
        yield original, actor, text2, actor2
