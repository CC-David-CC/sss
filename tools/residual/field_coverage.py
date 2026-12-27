"""Check question and command exposure in the compact two-field development study."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from sss.suites.episodic_memory.algebra import render
from sss.suites.episodic_memory.field_practice import ARMS, BASE, BATCH, PANELS, UPDATES, groups
from sss.suites.episodic_memory.game import Trace, finish, lessons, plan, scan
from sss.suites.episodic_memory.lexicon import IDS, LABEL, LEX, PAD, WIDTH, packed, units
from sss.suites.episodic_memory.worlds import tasks, world
from .field_report import STREAM, require
from .memory_roles import ANSWER, CALL, EXECUTE, ROW
from .prepare_memory import SCALES


# Little-endian uint16 compact streams at 10k, 100k and 1M, each new shard only.
PINS = (
    "8ed44ee19866045939c203ed19cf65df8f055abba8663b55063d4b8181be9bd7",
    "9ef0270eaccdd17871f9c972af5ba1937abaf25fed9251f6aa381b30050afbbb",
    "6b903a384b59e2a5f541c784988e1283e3a59ca962dab4acfff13b685d39819a",
)


def recreate(w):
    """Derive the compact stream from the independent row oracle for the coverage audit."""
    for task in tasks(w):
        observations, steps = [], []
        while (action := plan(task, observations)) is not None:
            value = scan(w.rows, action)
            observations.append(value)
            steps.append((action, value))
        trace = Trace(task, w.schema, tuple(steps), finish(task, observations))
        row = packed(trace, "compact")
        yield tuple(row + [PAD] * (WIDTH - len(row)))


class Coverage:
    def __init__(self):
        self.questions = set()
        self.calls = set()
        self.tokens = set()
        self.total = self.labels = self.n = 0

    def add(self, row):
        end = row.index(IDS["<question_end>"])
        self.questions.add(tuple(row[1:end]))
        stop = row.index(ANSWER)
        if CALL in row[end:stop]:
            i = row.index(CALL, end, stop) + 1
            j = row.index(EXECUTE, i, stop)
            self.calls.add(tuple(t - LABEL for t in row[i:j]))
        data = row[:row.index(PAD)] if PAD in row else row
        self.tokens.update(t % LABEL for t in data)
        self.total += len(data)
        self.labels += sum(t >= LABEL for t in data)
        self.n += 1

    def report(self, panel):
        q, c = [], []
        for bundle in groups(panel):
            for _, trace in bundle:
                q.append(units(trace.task.prompt))
                c.append(units(render(trace.steps[0][0], "compact", trace.schema)))

        def exposure(items, bank):
            seen = sum(t in bank for t in items)
            novel = sorted({LEX[k] for text in items for k in text if k not in self.tokens})
            return dict(items=len(items), exact=seen, unseen_tokens=novel,
                        uncovered=sum(any(k not in self.tokens for k in text) for text in items))

        return dict(questions=exposure(q, self.questions), first=exposure(c, self.calls))


def prefix(through=BASE, *, verify_all=False):
    index = Coverage()
    pins = []
    require(through in SCALES and WIDTH * 2 == ROW.size, "Unexpected study scale")
    for start, stop in zip((0, *SCALES), SCALES):
        h = hashlib.sha256()
        for i in range(start // 16, stop // 16):
            w = world("practice", i)
            items = list(recreate(w))
            require(len(items) == 16, "Incomplete world")
            if verify_all or i in (start // 16, stop // 16 - 1):
                for row, trial in zip(items, lessons(w), strict=True):
                    reference = packed(trial, "compact")
                    require(row == tuple(reference + [PAD] * (WIDTH - len(reference))),
                            "Example differs from SQLite")
            for row in items:
                h.update(ROW.pack(*row))
                index.add(row)
        require(h.hexdigest() == PINS[len(pins)], "Different compact parent shard")
        pins.append(h.hexdigest())
        if stop == through:
            break
    require(index.n == through, "Wrong parent length")
    return index, pins


def continuation(parent, path, pin):
    index = deepcopy(parent)
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * ROW.size), b""):
            h.update(block)
            require(len(block) % ROW.size == 0, "Truncated continuation")
            for row in ROW.iter_unpack(block):
                index.add(row)
    require(h.hexdigest() == pin, "Different continuation")
    require(index.n == BASE + UPDATES * BATCH, "Wrong continuation length")
    return index


def audit(bank, *, verify_all=False):
    parent, pins = prefix(verify_all=verify_all)
    result = dict(parent_sha256=pins, tokens=parent.total, labels=parent.labels,
                  base={k: parent.report(k) for k in PANELS})
    for arm in ARMS:
        index = continuation(parent, bank / arm, STREAM[arm])
        result[arm] = {k: index.report(k) for k in PANELS}
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bank", type=Path)
    p.add_argument("--verify-all", action="store_true", help="Check all 1M parent rows against SQLite")
    args = p.parse_args()
    print(json.dumps(audit(args.bank, verify_all=args.verify_all), sort_keys=True, indent=2))
