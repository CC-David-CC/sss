"""Interventions on a second retrieval. Frozen episodes never become training examples."""

from dataclasses import dataclass, replace
import re

from .algebra import Action, Memory, parse, render
from .game import SECOND, Trace, demonstrate, lessons
from .lexicon import IDS, LABEL, commands, observe, packed, prompt, units
from .worlds import tasks, world

CALL, EXECUTE, ANSWER, STOP = (IDS[x] for x in ("<call>", "<execute>", "<answer>", "<stop>"))
ID_OPS = ("read", "actor", "link", "parent")


@dataclass(frozen=True)
class Case:
    panel: str
    index: int
    trace: Trace
    renamed: Trace | None


def rename_parent(w, trace):
    """Rename the returned ID in the whole database, leaving every answer intact."""
    if len(trace.steps) != 2 or trace.steps[0][0].op != "link":
        raise ValueError("Expected two calls through a parent")
    (first, value), (second, _) = trace.steps
    old = int(value)
    grandparent = next(r.parent for r in w.rows if r.id == old)
    excluded = {old, first.arg, grandparent}
    # Keep both IDs valid. Never rename the event named in the question or its grandparent.
    other = next((old-1+i) % 24+1 for i in range(1, 24) if (old-1+i) % 24+1 not in excluded)
    swap = {old: other, other: old}
    rows = tuple(r._replace(id=swap.get(r.id, r.id), parent=swap.get(r.parent, r.parent))
                 for r in w.rows)
    twin = replace(w, rows=rows)
    with Memory(twin) as memory:
        changed = demonstrate(twin, trace.task, memory)
    if (second.arg != old or changed.steps != ((first, str(other)), (Action(second.op, other), trace.answer))
            or changed.answer != trace.answer):
        raise ValueError("Renaming changed the task")
    return changed


def cases(n=8):
    """Original panels, plus a within-world four-way contrast on one shared event."""
    for i in range(n):
        for panel in ("atomic", "composition"):
            w = world(panel, i)
            examples = {t.task.skill: t for t in lessons(w)}
            for t in examples.values():
                if t.task.skill in SECOND:
                    yield Case(panel, i, t, rename_parent(w, t))
                elif t.task.skill in ("recover_actor", "fallback"):
                    yield Case(panel, i, t, None)
            if panel == "composition":
                # These additional questions are not independent observations of the benchmark.
                anchor = examples["grandparent"]
                target_id = anchor.task.arg
                source = next(t for t in tasks(replace(w, split="atomic")) if t.skill == "follow")
                for skill in SECOND:
                    task = source if skill == "follow" else examples[skill].task
                    pattern = rf"\b{task.arg}\b"
                    text, edits = re.subn(pattern, str(target_id), task.prompt)
                    if edits != 1:
                        raise ValueError("Expected one event ID")
                    task = replace(task, prompt=text, arg=target_id)
                    with Memory(w) as memory:
                        t = demonstrate(w, task, memory)
                    if t.steps[0] != anchor.steps[0] or (skill == "grandparent" and t != anchor):
                        raise ValueError("Unmatched first call")
                    yield Case("matched", i, t, rename_parent(w, t))


def prefixes(t, mode, hidden=False):
    """No answer or second command is appended. Preserve the original generation limits."""
    a, obs = t.steps[0]
    first = prompt(t.task)
    call = [CALL, *units(render(a, mode, t.schema)), EXECUTE]
    result = ([IDS["<result>"], IDS["<hidden>"], IDS["<result_end>"]]
              if hidden else observe(obs))
    context = first + call + result
    row = packed(t, mode, "blind" if hidden else "clean")
    stop = row.index(IDS["<result_end>"])+1
    if context != [x % LABEL for x in row[:stop]]:
        raise ValueError("Different from the student prefix")
    return (tuple(first), 0), (tuple(context), len(call))


def classify(tokens, mode, schema):
    """Decode at most one completed decision. Never execute the generated text."""
    if not tokens or tokens[-1] not in (EXECUTE, STOP):
        return "limit"
    if tokens[-1] == STOP:
        return "answer" if tokens[0] == ANSWER else "invalid"
    text = commands(schema, mode).get(tuple(tokens[1:-1])) if tokens[0] == CALL else None
    return parse(text, mode, schema) if text is not None else "invalid"


def requests(items, mode):
    """Queue unique decoder inputs only. A case key never enters the model."""
    queue = {}
    for c in items:
        first, clean = prefixes(c.trace, mode)
        queue[first] = queue[clean] = None
        if c.renamed:
            alt_first, alt = prefixes(c.renamed, mode)
            blind = prefixes(c.trace, mode, True)[1]
            if (alt_first != first or blind != prefixes(c.renamed, mode, True)[1]
                    or len({clean, alt, blind}) != 3):
                raise ValueError("Broken pairing")
            queue[alt] = queue[blind] = None
    return tuple(queue)


def same_id(decision, required):
    """A matching numeric argument to e.g. a count is not an event-ID lookup."""
    return (isinstance(decision, Action) and decision.op in ID_OPS
            and decision.arg == required.arg)


def compare(items, mode, generated):
    """Aggregate only. The second decision always starts on an exact first result."""
    from collections import Counter

    if set(generated) != set(requests(items, mode)):
        raise ValueError("Incomplete decisions")
    totals, matched = {}, {}
    for c in items:
        t = c.trace
        first, clean = prefixes(t, mode)
        cold = classify(generated[first], mode, t.schema)
        second = classify(generated[clean], mode, t.schema)
        initial = cold == t.steps[0][0]
        group = (c.panel, t.task.skill, len(t.steps))
        row = totals.setdefault(group, Counter())
        row.update(n=1, first=int(initial))
        label = second.op if isinstance(second, Action) else second
        row["choice_"+label] += 1
        if len(t.steps) == 1:
            correct = tuple(generated[clean]) == (ANSWER, *units(t.answer), STOP)
            row.update(answer_exact=int(correct), both=int(correct and initial))
            continue
        target = t.steps[1][0]
        exact = second == target
        bound = same_id(second, target)
        row.update(correct_op=int(label == target.op), correct_id=int(bound), exact=int(exact),
                   both=int(initial and exact), text_right_id=int(bound and label == "read"))
        if not c.renamed:
            continue
        other = prefixes(c.renamed, mode)[1]
        hidden = prefixes(t, mode, True)[1]
        twin = classify(generated[other], mode, t.schema)
        blind = classify(generated[hidden], mode, t.schema)
        changed = c.renamed.steps[1][0]
        bound_twice = bound and same_id(twin, changed)
        exact_twice = exact and twin == changed
        if changed.arg == target.arg or changed.op != target.op:
            raise ValueError("Not an ID-only edit")
        row.update(moved_id=int(bound_twice), moved_exact=int(exact_twice),
                   moved_text=int(bound_twice and second.op == twin.op == "read"),
                   hidden_id=int(same_id(blind, target)), hidden_exact=int(blind == target))
        if c.panel == "matched":
            choices = matched.setdefault(c.index, {})
            if target.op in choices:
                raise ValueError("Repeated field")
            choices[target.op] = (second, twin, exact_twice)
    contrasts = Counter()
    for fields in matched.values():
        if set(fields) != set(ID_OPS):
            raise ValueError("Incomplete four-field comparison")
        same_text = all(isinstance(a, Action) and a.op == "read" for a,b,_ in fields.values())
        all_text = same_text and all(isinstance(b, Action) and b.op == "read" for a,b,_ in fields.values())
        common = {a for a,_,_ in fields.values()}
        contrasts.update(n=1, same_clean=int(len(common)==1 and all(isinstance(a, Action) for a in common)),
                         text_clean=int(same_text), text_both=int(all_text),
                         all_eight_exact=int(all(hit for _,_,hit in fields.values())))
    records = []
    for (panel, skill, depth), counts in sorted(totals.items()):
        records.append(dict(panel=panel, skill=skill, calls=depth, **counts))
    return dict(rows=records, contrasts=dict(contrasts), prefixes=len(generated))
