"""Composition banks. All training is on practice graphs, separated from six-view probes."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from random import Random

from sss.records import digest
from ..reader_address import topology
from ..reader_compose import KEYS, OMIT, functions, views
from .diagnose import NAMES, need, new_pair, panels, program, used_graphs

MATRICES = {
    "concentrated": ((2, 0, 1, 0), (0, 3, 0, 0), (1, 0, 1, 1), (0, 0, 1, 2)),
    "balanced": ((2, 1, 0, 0), (0, 2, 1, 0), (0, 0, 2, 1), (1, 0, 0, 2)),
}
COMMON = ("AD", "BA", "BD", "CB", "DB")
READINGS = (0, 3072, 6144, 9216, 12288)
SEEDS = (7612, 7613, 7614)
MODES = ("binary", "concentrated", "balanced", "curriculum")
COUNTS = {2: (8, 8), 3: (16, 32), 4: (32, 96), 8: (512, 3584)}
SPLITS = ("practice", "validation", "fresh", "confirm")
# Independent synthetic table generation streams for different uses and lengths.
OFFSETS = {2: 440000, 3: 450000, 4: 460000, 8: 470000}


@lru_cache(maxsize=3)
def block(arm):
    if arm == "binary":
        return ((0, 0), (0, 1), (1, 1))*4
    m = MATRICES[arm]
    pairs = tuple((i, j) for i in range(4) for j in range(4) for _ in range(m[i][j]))
    need(len(pairs) == 12 and len(set(pairs)) == 8 and OMIT not in pairs
         and all(Counter(a) == dict.fromkeys(range(4), 3) for a in zip(*pairs))
         and sum(i == j for i, j in pairs) == 8 and sum(i//2 != j//2 for i, j in pairs) == 2
         and set(COMMON).isdisjoint(map(program, pairs)), "Exposure mismatch")
    if arm == "balanced":
        need(all(sum(bool(v) for v in r) == 2 for r in m), "Unbalanced fan-out")
    return pairs


def withheld(ops, arm="balanced"):
    allowed = block(arm)
    return tuple(i for i in range(len(ops)-1) if ops[i:i+2] not in allowed)


def stratum(ops):
    holes = withheld(ops)
    if not holes:
        return "practiced"
    if len(holes) != 1:
        return "multiple"
    if len(ops) == 2:
        return "one_only"
    if holes[0] == 0:
        return "one_early"
    return "one_late" if holes[0] == len(ops)-2 else "one_middle"


@lru_cache(maxsize=4)
def feasible(length):
    need(length in COUNTS, "Unregistered depth")
    groups = defaultdict(list)
    for ops in product(range(4), repeat=length):
        groups[stratum(ops)].append(ops)
    counts = {k: len(v) for k, v in groups.items()}
    need((counts["practiced"], sum(n for k, n in counts.items() if k.startswith("one_"))) ==
         COUNTS[length] and sum(counts.values()) == 4**length, "Wrong path counts")
    return {k: tuple(v) for k, v in groups.items()}


def lesson_blocks(seed, arm, updates=12288):
    """Generate matched streams by request, then slice every eight. No BA or test-time edits."""
    need(seed in SEEDS and arm in MODES and 0 < updates <= 12288 and updates % 3 == 0, "Wrong lesson")
    shuffle, tables, seq = [Random(f"learned/v1/{seed}/{n}") for n in ("ops", "graphs", "depth")]
    base = block(arm) if arm != "curriculum" else (2, 3, 4)*4
    allowed = set(block("balanced" if arm == "curriculum" else arm))
    for j in range(updates*8//12):
        for i, obj in enumerate(shuffle.sample(base, 12)):
            ops = seq.choice(feasible(obj)["practiced"]) if arm == "curriculum" else obj
            need(all(ops[p:p+2] in allowed and ops[p:p+2] != OMIT for p in range(len(ops)-1)),
                 "Practice leakage")
            yield tables.randrange(64), (i+j) % 12, ops


def bank(split, length=2, binary=False):
    """Binary panels are unchanged. Four-operation panels have two disjoint ordinary tables."""
    need(split in SPLITS and length in COUNTS and (not binary or length == 2), "Bad split")
    data = panels()
    if binary and split != "confirm":
        return tuple((pair,) for pair in data[split])
    # Distinct index ranges, check cross-bank uniqueness with verify_disjoint before any training.
    used = used_graphs()
    start = OFFSETS[length]+500*SPLITS.index(split)+(300 if binary else 0)
    n = (48 if binary else 64 if split == "practice" else 12)
    out = []
    for t in range(n):
        a = data[split][t] if length == 2 and split != "confirm" else new_pair(used, "base", start+t)
        episode = (a,) if binary else (a, new_pair(used, "other", start+100+t))
        out.append(episode)
    return tuple(out)


def verify_disjoint():
    """Only topology and hashes enter the manifest. The confirmation graphs remain unscored."""
    from .diagnose import probes
    ids, summary = set(), {}
    for length in COUNTS:
        for split in SPLITS:
            if length > 2 and split == "practice":
                continue
            episodes = bank(split, length)
            for pair in episodes:
                for rows, other in pair:
                    pin = topology(rows)
                    need(pin == topology(other) and pin not in ids, "Graph reused")
                    ids.add(pin)
            summary[f"{length}/{split}"] = digest(episodes)
    for split in SPLITS:
        episodes = bank(split, binary=True)
        # Reuse the exact historical table 0 for matched binary and four-operation comparisons.
        if split == "confirm":
            for ((rows, _),) in episodes:
                pin = topology(rows)
                need(pin not in ids, "Confirmation overlap")
                ids.add(pin)
        summary[f"binary/{split}"] = digest(episodes)
    edit_ids = {topology(graph) for *_, a, b in probes()[0] for graph in (a, b)}
    need(not edit_ids & ids, "Probe overlap")
    return summary


def depth_requests(length, n):
    """One request per key per stratum per table, sampled without model outcomes."""
    for name, choices in feasible(length).items():
        rng = Random(f"depth/v1/{length}/{name}")
        for table in range(n):
            for key in KEYS:
                yield table, key, rng.choice(choices), name


@lru_cache(maxsize=2048)
def maps_for(episode):
    return tuple(f for pair in episode for f in functions(pair[0]))


def solve_path(episode, key, ops):
    need(key in KEYS and 2 <= len(ops) <= 8, "Bad request")
    maps = maps_for(episode)
    path = []
    for op in ops:
        need(op in range(len(maps)), "Bad operation")
        key = maps[op][key]
        path.append(key)
    return tuple(path)


def six(episode, key, ops):
    """Edit within one table. Invert the changed first relation to keep the intermediate."""
    maps = maps_for(episode)
    a = (ops[0] ^ 1, *ops[1:])
    b = (ops[0], ops[1] ^ 1, *ops[2:])
    middle = maps[ops[0]][key]
    alt = maps[a[0]].index(middle)
    group = ((key, ops, 0), ((key+1) % 12, ops, 0), (key, a, 0), (key, ops, 1), (alt, a, 0), (key, b, 0))
    target = solve_path(episode, key, ops)[-1]
    for name, (start, seq, order) in zip(NAMES, group, strict=True):
        final = solve_path(episode, start, seq)[-1]
        need((target == final) == (name in ("original", "order", "alternative")), "Invalid edit")
    if len(maps) == 2:
        original = views(episode[0], key, ops)
        need(all((r.key, r.ops, r.table) == (k, o, episode[0][u])
                 for r, (k, o, u) in zip(original.values(), group, strict=True)), "Historical drift")
    return group
