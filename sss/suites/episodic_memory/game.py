"""Executable demonstrations, independent event-list checks and bounded interactive grading."""

from collections import Counter
from dataclasses import dataclass

from .algebra import Action, LIMIT, MODES, Memory, parse, render
from .worlds import PROJECTS, Task, tasks, world
from sss.records import digest

SECOND = {"follow": "read", "follow_actor": "actor", "grandparent": "link", "follow_parent": "parent"}
RECOVER = {"fallback": "read", "recover_actor": "actor"}


def scan(rows, action):
    """Compute a scalar directly over typed events, independently of SQLite."""
    op, n = action
    by_id = {r.id: r for r in rows}
    room = [r for r in rows if r.session == n]
    if op in ("actor", "read", "link", "parent"):
        r = by_id[n]
        if op == "parent":
            return by_id[r.parent].content if r.parent else "empty"
        return {"actor": r.actor, "read": r.content, "link": str(r.parent)}[op]
    if op == "count":
        return str(len(room))
    if op == "either":
        return str(sum(r.session == n or r.actor == "mia" for r in rows))
    if op == "after":
        return str(sum(r.time > n for r in rows))
    if op == "search":
        room = [r for r in rows if PROJECTS[n-1] in r.content.split()]
    if op == "current":
        room = [r for r in room if r.kind == "set"]
    if not room:
        return "empty"
    if op == "first":
        return str(min(r.time for r in room))
    if op == "group":
        return str(max(Counter(r.actor for r in room).values()))
    last = max(room, key=lambda r: r.time)
    if op == "nested":
        return last.actor
    if op not in ("current", "last", "search"):
        raise ValueError("Unknown intent")
    return last.content


def plan(t, seen):
    if t.skill == "known":
        return None
    if not seen:
        op = {"missing": "current", "fallback": "last", "recover_actor": "nested"}.get(t.skill, t.skill)
        return Action("link" if op in SECOND else op, t.arg)
    if len(seen) == 1:
        if t.skill in SECOND:
            return Action(SECOND[t.skill], int(seen[0]))
        if t.skill in RECOVER and seen[0] == "empty":
            return Action(RECOVER[t.skill], t.other)
    return None


def finish(task, observations):
    if task.skill == "known":
        return str(task.arg)
    if observations[-1] == "empty":
        return "unknown"
    if task.skill in ("current", "missing"):
        return observations[-1].split()[-1]
    return observations[-1]


@dataclass(frozen=True)
class Trace:
    task: Task
    schema: int
    steps: tuple[tuple[Action, str], ...]
    answer: str

    def trajectory(self, mode):
        yield "question", self.task.prompt
        for action, observation in self.steps:
            yield "action", render(action, mode, self.schema)
            yield "observation", observation
        yield "answer", self.answer


def demonstrate(w, t, db):
    """A fresh query allowance per episode on the immutable database."""
    db.calls = 0
    steps, seen = [], []
    while (a := plan(t, seen)) is not None:
        value = db.ask(render(a, "sql", w.schema), "sql")
        if value != scan(w.rows, a):
            raise ValueError("Reference query disagrees with scan")
        steps.append((a, value))
        seen.append(value)
    return Trace(t, w.schema, tuple(steps), finish(t, seen))


def lessons(w):
    with Memory(w) as db:
        return [demonstrate(w, t, db) for t in tasks(w)]


def practice(start, stop, seed=1701):
    """Absolute offsets support exact sharding and continuation."""
    if not 0 <= start < stop <= 16_000_000:
        raise ValueError("Invalid lesson range")
    for i in range(start//16, (stop+15)//16):
        w = world("practice", i, seed)
        rows = lessons(w)
        if len(rows) != 16:
            raise ValueError("Practice balance changed")
        yield from rows[max(0, start-16*i):stop-16*i]


def play(w, task, mode, policy):
    """Call a policy with public messages only. It returns (action|answer, text)."""
    if mode not in MODES:
        raise ValueError("Unknown representation")
    history = [("question", task.prompt)]
    attempts, errors, cost = [], 0, 0
    answer, reason = None, "limit"
    with Memory(w) as db:
        expected = demonstrate(w, task, db)
        db.calls = 0
        for _ in range(LIMIT+1):
            kind, text = policy(tuple(history))
            if kind not in ("action", "answer") or type(text) is not str or len(text) > 300:
                reason = "invalid"
                break
            cost += len(text.encode())
            if kind == "answer":
                answer, reason = text, "end"
                break
            if db.calls == LIMIT:
                break
            history.append((kind, text))
            try:
                value = db.ask(text, mode)
                attempts.append(parse(text, mode, w.schema))
            except ValueError:
                errors += 1
                value = "invalid"
            history.append(("observation", value))
        queries = db.calls
    path = [a for a, _ in expected.steps]
    good = answer == expected.answer
    return dict(correct=good, exact=good and not errors and attempts == path, stopped=answer is not None,
                premature=answer is not None and queries < len(path), excess=max(0, queries-len(path)),
                queries=queries, bytes=cost, errors=errors, reason=reason)


def reference(trace, mode):
    replies = iter((k, v) for k, v in trace.trajectory(mode) if k in ("action", "answer"))
    return lambda history: next(replies)


def assess(policy, mode, split="atomic", count=1, seed=1701):
    """Model-independent development adapter. Never exports trajectories."""
    if split == "practice" or not 1 <= count <= 1024:
        raise ValueError("Expected a development panel")
    stats = {}
    for i in range(count):
        w = world(split, i, seed)
        for task in tasks(w):
            outcome = play(w, task, mode, policy)
            entry = stats.setdefault(task.skill_id, Counter())
            entry["n"] += 1
            entry.update({k: int(v) for k, v in outcome.items() if k != "reason"})
    return dict(panel=digest([split, seed, count, mode, [world(split, i, seed).identity for i in range(count)]]),
                skills=stats)
