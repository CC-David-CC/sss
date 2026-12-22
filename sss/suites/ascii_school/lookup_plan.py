"""Construct matched, outcome-independent lookup practice schedules in memory."""

import re
from collections import Counter

from sss.records import digest
from .lookup_diversity import vary
from .residual_report import require


def plan(guard, lessons, pools, cursors, rounds, parent_candidate):
    """Return private matched selections and their training-only replacements.

    Both arms use uniform skill selection from identical initial cursors. The
    returned exclusion set includes both arms' practice, including generated
    prompts, and the guard's existing protected case IDs. A caller must use a
    common union across seeds when creating paired fresh panels. No model or
    evaluation score participates in this schedule.
    """
    rounds = tuple(rounds)
    require(
        rounds and len(rounds) <= 64 and all(type(n) is int and n > 0 for n in rounds)
        and rounds == tuple(range(rounds[0], rounds[0] + len(rounds))),
        "Expected a contiguous bounded window",
    )
    require(
        isinstance(parent_candidate, str) and re.fullmatch(r"[0-9a-f]{64}", parent_candidate),
        "Missing parent candidate",
    )
    require(set(pools) == set(guard.tree.leaves), "Wrong skill pools")
    flat = [identity for values in pools.values() for identity in values]
    require(
        len(flat) == len(set(flat)) and set(flat) == set(lessons)
        and all(digest(lessons[k]) == k for k in flat)
        and all(lessons[k]["skill_id"] == skill for skill, values in pools.items() for k in values),
        "Changed practice pool",
    )
    require(
        set(cursors) <= set(pools)
        and all(type(value) is int and value >= 0 for value in cursors.values()),
        "Invalid practice cursors",
    )
    guard.validate_lessons(lessons)
    source_prompts = {lesson["row"]["id"] for lesson in lessons.values()}
    require(len(source_prompts) == len(lessons), "Repeated practice prompt")
    blocked = source_prompts | set(guard.tree.cases)
    positions = Counter(cursors)
    replacement = {}
    schedule = []
    for n in rounds:
        source = guard._select(pools, sorted(pools), positions, [])
        require(len(source) == guard.round_examples and len(set(source)) == len(source), "Bad selection")
        treated = []
        for identity in source:
            lesson = lessons[identity]
            if lesson["skill_id"] == "ascii.lookup":
                changed = vary(lesson, n, blocked)
                new_id = digest(changed)
                require(new_id not in lessons and new_id not in replacement, "Repeated generated lesson")
                blocked.add(changed["row"]["id"])
                replacement[new_id] = changed
                treated.append(new_id)
            else:
                treated.append(identity)
        require(len(treated) == len(set(treated)), "Repeated treated lesson")
        schedule.append({"round": n, "control": source, "treatment": treated,
                         "cursors_after": dict(positions)})
    guard.validate_lessons(replacement)
    result = {
        "policy": guard.policy_id, "parent": parent_candidate,
        "protected_ids_digest": digest(sorted(guard.tree.cases)),
        "initial_cursors": dict(cursors),
        "schedule": schedule, "replacements": replacement,
        "excluded": frozenset(blocked), "final_cursors": dict(positions),
    }
    result["identity"] = plan_identity(result)
    return result


def plan_identity(result):
    return digest({
        "format": "lookup-distractors-plan-v1", "policy": result["policy"],
        "parent": result["parent"], "initial_cursors": result["initial_cursors"],
        "protected_ids_digest": result["protected_ids_digest"],
        "final_cursors": result["final_cursors"], "schedule": result["schedule"],
    })


def common_exclusions(plans):
    """Combine training exclusions for three paired seeds before fresh panels exist."""
    require(len(plans) == 3, "Three seed plans required")
    require(all(plan_identity(p) == p["identity"] for p in plans), "Plan changed")
    require(len({p["parent"] for p in plans}) == 3, "Distinct parents required")
    require(len({p["protected_ids_digest"] for p in plans}) == 1, "Different protected cases")
    windows = [tuple(r["round"] for r in p["schedule"]) for p in plans]
    require(windows[0] and all(w == windows[0] for w in windows), "Different windows")
    return frozenset().union(*(p["excluded"] for p in plans))
