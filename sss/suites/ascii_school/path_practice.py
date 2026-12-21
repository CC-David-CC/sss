"""Matched diversity contrast. All rendered examples are training-only."""

import re

from sss.records import digest

from .chat import text
from .exercises import group, labels, one, rand
from .school import School, verify

VERSION = "path-practice-v1"
ARMS = ("repeat", "rename", "repeat_aux", "rename_aux")


def route(prompt):
    header, body = prompt.split("\n")
    start = header.split()[2][:-1]
    links = {}
    for record in body.split():
        if "->" in record:
            key, value = record.split("->")
            if key in links:
                raise ValueError("Repeated address")
            links[key] = value
    return links[start]


def lesson_set(arm, step):
    if arm not in ARMS or type(step) != int or not 0 <= step < 48:
        raise ValueError("Unknown path treatment")
    # Each update sees three graphs, one per depth. Revisit after eight updates.
    cycle, within = divmod(step, 8)
    for depth in (1, 2, 3):
        index = 3 * within + depth - 1
        rows = list(group(VERSION, index, depth))
        body = text(rows[0]["items"][0]).split("\n")[1]
        names = sorted(set(re.findall(r"\b[A-Z][0-9]\b", body)))
        # The missing endpoint also occurs as a link destination.
        if len(names) != 4 * (depth + 1):
            raise ValueError("Address coverage")
        mapping = dict(
            zip(
                names,
                labels(rand(f"{VERSION}/{index}/{cycle}"), len(names)),
                strict=True,
            )
        )
        for r in rows:
            prompt, answer = map(text, r["items"])
            address = route(prompt)
            if arm.startswith("rename") and cycle:
                prompt = re.sub(
                    r"\b[A-Z][0-9]\b", lambda m, mapping=mapping: mapping[m[0]], prompt
                )
                address = mapping[address]
            # Distinct surface from historical and future ordinary school panels.
            header, body = prompt.split("\n")
            prompt = header + " Practice.\n" + body
            row = one("path_check", prompt, answer)
            verify(row)
            if route(prompt) != address:
                raise ValueError("Route mismatch")
            item = {"skill_id": "ascii.path_check", "row": row}
            yield School.example(item, digest(item)), address


def lessons(arm, trial):
    if trial not in (1, 2):
        raise ValueError("Unexpected trial")
    pairs = [
        pair for i in range(24 * (trial - 1), 24 * trial) for pair in lesson_set(arm, i)
    ]
    return [e for e, _ in pairs], {e["lesson_id"]: v for e, v in pairs}
