"""Synthetic histories. Only schema and question strings belong in a prompt."""

from dataclasses import dataclass
from random import Random
from typing import NamedTuple

from sss.records import digest

VERSION = "relational-memory-v1"
SCHEMAS = (
    ("events", "event_id", "session_id", "parent_id", "timestamp", "actor", "event_type", "content"),
    ("history", "entry", "room", "source", "tick", "owner", "kind", "body"),
    ("archive", "item", "channel", "origin", "time", "author", "category", "note"),
)
PROJECTS = ("Atlas", "AtlasX", "Beta", "Cedar")
PEOPLE = ("mia", "jo", "lee", "sam")
SPLITS = ("practice", "atomic", "wording", "schema", "composition", "combined", "capacity")
STAGES = ("read", "actor", "after", "either", "last", "count", "parent", "group", "nested",
          "search", "current", "follow", "fallback", "known", "first", "missing")
COMPOSE = ("follow_actor", "grandparent", "follow_parent", "recover_actor")


class Event(NamedTuple):
    id: int
    session: int
    parent: int
    time: int
    actor: str
    kind: str
    content: str


@dataclass(frozen=True)
class World:
    split: str
    seed: int
    index: int
    schema: int
    rows: tuple[Event, ...]

    @property
    def identity(self):
        return digest([VERSION, self.split, self.seed, self.index, self.schema, self.rows])


@dataclass(frozen=True)
class Task:
    skill: str
    arg: int
    other: int
    prompt: str

    @property
    def skill_id(self):
        return "memory."+self.skill


def world(split, index, seed=1701, size=24):
    if split not in SPLITS or type(index) is not int or not 0 <= index < 10_000_000:
        raise ValueError("Invalid world family")
    if type(size) is not int or not 24 <= size <= 65536:
        raise ValueError("Invalid history size")
    rng = Random(digest([VERSION, split, seed, index]))
    schema = 2 if split in ("schema", "combined") else index % 2
    # Allocate different identifiers and timestamps. A late restart is never a new setting.
    ids = rng.sample(range(1, 25), 24)
    times = sorted(rng.sample(range(1, 49), 24))
    sessions = list(range(1, 5))*6
    rng.shuffle(sessions)
    # Keep six messages on average, with varying sizes. Each project gets a correction.
    sessions[:12] = list(range(1, 5))*3
    sessions[:12] = rng.sample(sessions[:12], 12)
    log, last, ports = [], {}, {}
    for j, s in enumerate(sessions):
        name = PROJECTS[s-1]
        i = ids[j]
        parent = last.get(s, 0)
        last[s] = i
        prior = ports.setdefault(s, [])
        if len(prior) < 2 or (j < 20 and rng.randrange(3) == 0):
            choices = [n for n in range(8000, 8016) if n not in prior[-1:]]
            value = prior[0] if len(prior) == 2 and rng.randrange(2) else rng.choice(choices)
            prior.append(value)
            kind, content = "set", f"{name} port {value}"
        else:
            kind = rng.choice(("reply", "tool", "note", "restart", "choice"))
            content = name+" "+rng.choice(("ok", "ready", "later", "done"))
        log.append(Event(i, s, parent, times[j], rng.choice(PEOPLE), kind, content))
    # Large histories add unrelated sessions without renumbering the target events.
    for j in range(24, size):
        log.append(Event(j+1, 9, 0, 2*j+1, rng.choice(PEOPLE), "note", "Delta ready"))
    rng.shuffle(log)
    return World(split, seed, index, schema, tuple(log))


def tasks(w):
    """One world per 16 practice lessons. Entire histories stay in one split."""
    rng = Random(digest([VERSION, w.split, w.seed, w.index, "requests"]))
    deep = [r for r in w.rows if r.session <= 4 and r.parent]
    parents = {r.id: r.parent for r in w.rows}
    chain = [r for r in deep if parents[r.parent]]
    long = w.split in ("wording", "combined")
    group = COMPOSE if w.split in ("composition", "combined") else STAGES
    result = []
    for skill in group:
        event = rng.randrange(1, 25)
        session = rng.randrange(1, 5)
        other = 0
        if skill in ("parent", "follow", "follow_actor"):
            arg = rng.choice(deep).id
        elif skill in ("grandparent", "follow_parent"):
            arg = rng.choice(chain).id
        elif skill == "after":
            arg = rng.randrange(1, 48)
        elif skill == "known":
            arg = rng.randrange(8000, 8016)
        elif skill in ("actor", "read"):
            arg = event
        elif skill in ("fallback", "recover_actor"):
            # Sometimes empty. The requested alternate is visible in either case.
            arg, other = rng.choice((session, 5)), event
        elif skill == "missing":
            arg = 5
        else:
            arg = session
        name = PROJECTS[session-1]
        if skill == "search":
            arg = session
        words = {
            "read": (f"show text of event {arg}", f"what did event {arg} say"),
            "actor": (f"who wrote event {arg}", f"give actor of event {arg}"),
            "after": (f"count events after time {arg}", f"how many events later than {arg}"),
            "either": (f"count session {arg} or mia", f"how many from mia or session {arg}"),
            "last": (f"latest text in session {arg}", f"what was last said in session {arg}"),
            "count": (f"count events in session {arg}", f"how many entries belong to session {arg}"),
            "parent": (f"join event {arg} to parent text", f"give preceding text linked to event {arg}"),
            "group": (f"largest actor count in session {arg}", f"most messages by one actor in session {arg}"),
            "nested": (f"actor at latest time in session {arg}", f"who spoke last in session {arg}"),
            "search": (f"search latest mention of {name}", f"find newest message mentioning {name}"),
            "current": (f"current port in session {arg}", f"what port applies now to session {arg}"),
            "follow": (f"read parent id then its text for event {arg}", f"follow parent of event {arg} for text"),
            "fallback": (f"latest text in session {arg} else text of event {other}",
                         f"if session {arg} is empty use event {other} otherwise latest text"),
            "known": (f"repeat {arg} without memory", f"echo {arg} directly"),
            "first": (f"first time in session {arg}", f"when did session {arg} start"),
            "missing": (f"current port in session {arg}", f"what port applies now to session {arg}"),
            "follow_actor": (f"read parent id then its actor for event {arg}", f"follow parent of event {arg} for actor"),
            "grandparent": (f"read parent id then its parent id for event {arg}", f"follow parent of event {arg} for parent id"),
            "follow_parent": (f"read parent id then join to parent text for event {arg}",
                              f"follow parent of event {arg} for preceding text"),
            "recover_actor": (f"latest actor in session {arg} else actor of event {other}",
                              f"if session {arg} is empty use actor of event {other} otherwise latest actor"),
        }
        prompt = "schema "+" ".join(SCHEMAS[w.schema])+" . "+words[skill][long]+" ?"
        result.append(Task(skill, arg, other, prompt))
    rng.shuffle(result)
    return result
