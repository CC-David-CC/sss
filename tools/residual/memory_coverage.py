"""Count question overlap without exposing questions or changing any split."""

import argparse
from collections import Counter

from sss.suites.episodic_memory.game import lessons, play, reference
from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.lexicon import units
from sss.suites.episodic_memory.worlds import tasks, world


PANELS = ("atomic", "wording", "schema", "composition", "combined")


def compare(practice, queries):
    """Compare full token sequences, including schema headers and arguments."""
    seen = set(practice)
    known = {token for row in seen for token in row}
    missing = set()
    n = exact = covered = 0
    for q in queries:
        n += 1
        exact += q in seen
        unseen = set(q) - known
        covered += not unseen
        missing.update(unseen)
    return n, exact, covered, len(missing)


def census(examples=100_000):
    if examples <= 0 or examples % 16:
        raise ValueError("Use whole practice histories")
    practice = {units(t.prompt) for i in range(examples // 16)
                for t in tasks(world("practice", i))}
    for panel in PANELS:
        queries = []
        counts = Counter()
        for i in range(8):
            w = world(panel, i)
            for trace in lessons(w):
                queries.append(units(trace.task.prompt))
                counts[len(trace.steps)] += 1
                for mode in MODES:
                    result = play(w, trace.task, mode, reference(trace, mode))
                    if not result["exact"] or result["queries"] != len(trace.steps):
                        raise ValueError("Failed reference replay")
        if set(counts) - {0, 1, 2}:
            raise ValueError("Changed read budget")
        yield panel, *compare(practice, queries), counts[0], counts[1], counts[2]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", type=int, default=100_000)
    args = parser.parse_args()
    print("panel,questions,seen_verbatim,all_units_seen,distinct_new_units,zero,one,two")
    for row in census(args.examples):
        print(*row, sep=",")
