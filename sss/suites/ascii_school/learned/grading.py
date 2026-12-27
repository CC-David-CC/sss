"""Stopped path scores. No oracle is available to the learned policy at prediction time."""

from collections import Counter, defaultdict
from itertools import product

from ..reader_compose import KEYS, PROGRAMS
from ..structured_teaching import PAYLOAD, STOP
from .curriculum import block, depth_requests, program, six, solve_path, stratum, withheld
from .diagnose import NAMES, need

METRICS = ("original", "strict", "endpoint", "final_strict", "in_family")


def groups(episodes, length=2, *, depth=False):
    if depth:
        rows = depth_requests(length, len(episodes))
    else:
        need(length == 2, "Use the depth panel")
        ops = PROGRAMS if len(episodes[0]) == 1 else tuple(product(range(4), repeat=2))
        rows = ((table, k, seq, program(seq)) for table, seq, k in product(range(len(episodes)), ops, KEYS))
    for table, k, seq, label in rows:
        edits = six(episodes[table], k, seq)
        yield (table, k, program(seq), label), [(table, key, task, order) for key, task, order in edits]


def judge(episode, key, ops, trace):
    """Grade a raw execution. Lucky early answers are failures even for endpoint accuracy."""
    goal = solve_path(episode, key, ops)
    size = len(ops)
    errors, reason, frontier, calls = {}, None, 0, 0
    got, termination = False, "budget"
    for j, row in enumerate(trace):
        alive, table, relation, source, final, register, symbol, stop, called, valid = row
        if not alive:
            break
        need(j < size, "Request exceeded the caller budget")
        calls += called
        problems = []
        if table*2+relation != ops[j]:
            problems.append("operation")
        if source != int(j > 0):
            problems.append("source")
        if final != int(j == size-1):
            problems.append("early" if final else "over_budget")
        if not called:
            problems.append("bad_action")
        elif stop != STOP:
            problems.append("bad_stop")
        elif not valid:
            problems.append("bad_symbol")
        if register != (goal[j-1] if j else key):
            problems.append("input_key")
        if called and not final and symbol != goal[j]:
            problems.append("wrong_key")
        if called and final and symbol != goal[-1]+PAYLOAD:
            problems.append("wrong_value")
        for flag in problems:
            errors.setdefault(flag, j+1)
        if reason is None and problems:
            reason = (j+1, problems[0])
        if reason is None:
            frontier = j+1
        if not valid:
            termination = "invalid"
            break
        if final:
            got = j+1 == size and symbol == goal[-1]+PAYLOAD and stop == STOP
            termination = "on_time" if j+1 == size else "early"
            break
    strict = got and frontier == size
    if reason is None and not strict:
        errors.setdefault("budget", frontier+1)
        reason = (frontier+1, "budget")
    return dict(path=strict, final=got, first=reason, flags=errors, through=frontier,
                termination=termination, calls=calls, revisit=len(set((key, *goal))) <= size,
                cycle=goal[-1] in (key, *goal[:-1]))


def grade(episodes, descriptors, traces, arm):
    need(len(traces) == 6*len(descriptors), "Missing view")
    masks, rows, raw = {}, defaultdict(Counter), []
    for i, (gid, queries) in enumerate(descriptors):
        _, _, _, label = gid
        need(gid not in masks and len(queries) == 6, "Reused group")
        target = queries[0][2]
        kind = lambda seq: (bool(withheld(seq, arm)) if len(seq) == 2 else stratum(seq))
        families = [kind(q[2]) for q in queries]
        items = [judge(episodes[t], k, seq, traces[6*i+j]) for j, (t, k, seq, _) in enumerate(queries)]
        raw.append(items)
        original = items[0]
        flags = dict(original=original["path"], strict=all(v["path"] for v in items),
                     endpoint=original["final"], final_strict=all(v["final"] for v in items),
                     in_family=all(v["path"] for j, v in enumerate(items) if families[j] == families[0]))
        masks[gid] = flags
        crossing = any(h != families[0] for h in families[1:])
        keys = [label, "all", "crossing" if crossing else "noncrossing"]
        if len(target) == 2:
            family = "familiar" if target in block(arm) else "held"
            keys.extend([family, family+("_crossing" if crossing else "_only"),
                         "same_table" if target[0]//2 == target[1]//2 else "cross_table"])
        for key in keys:
            r = rows[key]
            r.update(flags)
            r["groups"] += 1
            r["calls"] += sum(v["calls"] for v in items)
            r["original_calls"] += original["calls"]
            r["accidental"] += original["final"] and not original["path"]
            for k in ("cycle", "revisit"):
                r[k] += original[k]
            r["stop_"+original["termination"]] += 1
            for j in range(len(target)):
                r[f"survived_{j+1}"] += original["through"] > j
            if original["first"] is not None:
                pos, reason = original["first"]
                r[f"first_{pos}_{reason}"] += 1
            for name, pos in original["flags"].items():
                r[f"flag_{pos}_{name}"] += 1
            for j, view in enumerate(NAMES):
                r["path_"+view] += items[j]["path"]
                r["cross_"+view] += families[j] != families[0]
    for key, r in rows.items():
        need(r["groups"] == r["original"]+sum(v for k, v in r.items() if k.startswith("first_")),
             f"Bad partition in {key}")
    return {k: dict(v) for k, v in rows.items()}, masks, raw
