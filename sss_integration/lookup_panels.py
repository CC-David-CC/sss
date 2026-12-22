"""Build private, disjoint research panels after practice schedules are fixed."""

import hashlib
import re

from sss.records import digest
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.chat import EOM, USER
from sss.suites.ascii_school.lookup_plan import common_exclusions
from sss.suites.ascii_school.residual_report import require
from .ascii_research import probe
from .lookup_contract import validate as validate_contract


def panel_digest(rows):
    return digest([[identity, skill, list(pair[0]), list(pair[1])]
                   for identity, pair, skill in rows])


def prompt(identity, pair):
    """Recover only the first user prompt and verify its opaque identity."""
    data, mask = pair
    require(len(data) == len(mask) and USER in data, "Missing user prompt")
    start = data.index(USER) + 1
    end = data.index(EOM, start)
    require(end < mask.index(1), "Unexpected prompt boundary")
    raw = bytes(data[start:end])
    require(hashlib.sha256(raw).hexdigest() == identity, "Wrong prompt identity")
    return raw.decode("ascii")


def build(host, rounds, practice_excluded):
    """Return one repeated fresh panel and one disjoint rotating panel per round.

    The caller supplies the union of all three seeds' planned practice and
    existing protected IDs. These are assessment inputs only and must never be
    passed to lesson selection or training.
    """
    rounds = tuple(rounds)
    require(
        rounds and len(rounds) <= 64 and all(type(n) is int and n > 0 for n in rounds)
        and rounds == tuple(range(rounds[0], rounds[0] + len(rounds))),
        "Expected a contiguous bounded window",
    )
    blocked = set(practice_excluded)
    exclusion_digest = digest(sorted(blocked))
    hashes = {}

    def panel(key):
        rows = list(probe(host, key, blocked))
        ids = [identity for identity, _, _ in rows]
        counts = {skill: sum(r[2] == skill for r in rows) for skill in SKILLS}
        require(
            len(ids) == len(set(ids)) == 168 and not set(ids) & blocked
            and all(count == 8 for count in counts.values()),
            "Invalid or overlapping panel",
        )
        blocked.update(ids)
        # The digest binds the private inputs and their answer masks without
        # exporting those inputs or their identifiers.
        hashes[str(key)] = panel_digest(rows)
        return rows

    retained = panel("lookup-diversity-retained-v1")
    fresh = {n: panel(n) for n in rounds}
    return {"retained": retained, "fresh": fresh, "panel_digests": hashes,
            "practice_exclusion_digest": exclusion_digest}


def audit_training(guard, source_lessons, plans, panels):
    """Reject fresh question substrings in planned training transcripts.

    Answers never enter the guard: only the first user prompt is extracted.
    The original frozen and blind protections remain active as well.
    """
    excluded = common_exclusions(plans)
    require(set(guard.tree.cases) <= excluded, "Missing protected case IDs")
    require(digest(sorted(guard.tree.cases)) == plans[0]["protected_ids_digest"], "Wrong protected cases")
    require(digest(sorted(excluded)) == panels["practice_exclusion_digest"], "Wrong practice exclusions")
    lessons = {}
    for plan in plans:
        for step in plan["schedule"]:
            for identity in (*step["control"], *step["treatment"]):
                lesson = source_lessons.get(identity, plan["replacements"].get(identity))
                require(lesson is not None and digest(lesson) == identity, "Missing or changed planned lesson")
                require(lesson["row"]["id"] in excluded, "Missing planned prompt exclusion")
                lessons[identity] = lesson
    groups = [("lookup-diversity-retained-v1", panels["retained"])]
    groups.extend((str(n), rows) for n, rows in panels["fresh"].items())
    require(set(panels["fresh"]) == {r["round"] for r in plans[0]["schedule"]}, "Fresh window changed")
    require(set(panels["panel_digests"]) == {name for name, _ in groups}, "Panel coverage changed")
    prompts, seen = [], set(excluded)
    for name, rows in groups:
        require(panel_digest(rows) == panels["panel_digests"][name], "Panel changed")
        require(len(rows) == 168 and all(sum(r[2] == skill for r in rows) == 8 for skill in SKILLS), "Invalid panel")
        for identity, pair, _ in rows:
            require(identity not in seen, "Duplicate panel question")
            seen.add(identity)
            prompts.append(prompt(identity, pair))
    guard.validate_lessons(lessons, extra_prompts=prompts)


def freeze_contract(guard, source_lessons, plans, panels, revision, sources):
    """Bind audited plans and panels without putting examples in the receipt."""
    require(isinstance(revision, str) and re.fullmatch(r"[0-9a-f]{40}", revision), "Invalid revision")
    require([s["seed"] for s in sources] == [4201, 4202, 4203], "Wrong seed order")
    require(
        all(s["candidate"] == p["parent"] and all(
            isinstance(s[key], str) and re.fullmatch(r"[0-9a-f]{64}", s[key])
            for key in ("candidate", "checkpoint", "manifest"))
            for s, p in zip(sources, plans, strict=True)),
        "Wrong parent sources",
    )
    audit_training(guard, source_lessons, plans, panels)
    receipt = {
        "schema": 1,
        "source_revision": revision,
        "rounds": [r["round"] for r in plans[0]["schedule"]],
        "parent_end": plans[0]["schedule"][0]["round"] - 1,
        "parents": [{"seed": s["seed"], "candidate": p["parent"],
                     "checkpoint": s["checkpoint"], "manifest": s["manifest"],
                     "policy": p["policy"], "plan": p["identity"]}
                    for s, p in zip(sources, plans, strict=True)],
        "protected_ids_digest": plans[0]["protected_ids_digest"],
        "practice_exclusion_digest": panels["practice_exclusion_digest"],
        "panel_digests": dict(panels["panel_digests"]),
    }
    validate_contract(receipt)
    return receipt


def verify_contract(guard, source_lessons, plans, panels, receipt, revision, sources):
    """Rebuild and audit before each bounded invocation or restart."""
    require(
        freeze_contract(guard, source_lessons, plans, panels, revision, sources) == receipt,
        "Lookup study contract changed",
    )
