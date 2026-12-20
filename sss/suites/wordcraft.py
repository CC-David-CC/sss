"""Synthetic WordCraft MCP next-action probes. No execution of model output."""

import random
from sss.records import digest, canonical

SKILLS = (
    "create",
    "read",
    "inspect",
    "write",
    "select",
    "bold",
    "undo",
    "redo",
    "save",
    "open",
)
NAMESPACE = "mcp__wordcraft"


def action(name, **kwargs):
    return dict(namespace=NAMESPACE, name=name, arguments=kwargs)


def example(seed, skill, level, index):
    if skill not in SKILLS or level not in (1, 2, 3, 4):
        raise ValueError("Unknown probe")
    rng = random.Random(digest([seed, skill, level, index]))
    ids = rng.sample(range(11, 9999), level)
    names = ["Note " + str(x) for x in rng.sample(range(10000, 99999), level)]
    target = index % level
    doc = ids[target]
    name = names[target]
    word = "Card" + str(rng.randrange(1000000))
    path = "Documents/" + name + ".docx"
    occurrence = 1 + index % level
    tasks = {
        "create": (
            "Create a blank document.",
            action("new_document", template="blank"),
        ),
        "read": ("Read the plain text.", action("get_text", doc=doc)),
        "inspect": (
            "Inspect the document blocks.",
            action("inspect_document", doc=doc),
        ),
        "write": (
            "Type exactly " + word + ". Leave out the period.",
            action("type_text", doc=doc, text=word),
        ),
        "select": (
            f"Select occurrence {occurrence} of {word}.",
            action("select_text", doc=doc, text=word, occurrence=occurrence),
        ),
        "bold": (
            "Make the current selection bold.",
            action(
                "execute",
                doc=doc,
                command="format.set",
                params={"props": {"bold": True}},
            ),
        ),
        "undo": (
            "Undo the last edit.",
            action("execute", doc=doc, command="edit.undo", params={}),
        ),
        "redo": (
            "Redo the edit just undone.",
            action("execute", doc=doc, command="edit.redo", params={}),
        ),
        "save": (
            "Save a new copy at " + path + ".",
            action("save_document", doc=doc, path=path),
        ),
        "open": ("Open " + path + ".", action("open_document", path=path)),
    }
    task, expected = tasks[skill]
    windows = list(zip(ids, names))
    rng.shuffle(windows)
    prompt = (
        "WordCraft. " + ", ".join(f"{n} is document {d}" for d, n in windows) + ". "
    )
    if level >= 2:
        prompt += f"The active window is {names[(target + 1) % level]}. "
    if level >= 3:
        prompt += "Do not edit other windows. "
    if skill not in ("open", "create"):
        prompt += "Use " + name + ". "
    return dict(
        id=digest(prompt + task),
        prompt=prompt + task,
        skill=skill,
        level=level,
        expected=expected,
    )


def grade(case, reply):
    return canonical(reply) == canonical(case["expected"])


def next_level(level, hits, total):
    if (
        type(hits) != int
        or type(total) != int
        or total < 32
        or not 0 <= hits <= total
        or level not in range(1, 5)
    ):
        raise ValueError("Use a complete panel of at least 32 decisions")
    if hits / total >= 0.9:
        return min(4, level + 1)
    if hits / total < 0.6:
        return max(1, level - 1)
    return level


def panel(seed, levels, count=32):
    if set(levels) != set(SKILLS) or not 32 <= count <= 512:
        raise ValueError("Incomplete panel")
    rows = [example(seed, k, levels[k], i) for k in SKILLS for i in range(count)]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate question")
    return rows


def describe():
    return dict(
        name="wordcraft",
        namespace=NAMESPACE,
        skills=list(SKILLS),
        levels=[1, 2, 3, 4],
        grading="Exact next action with explicit target",
        status="not_evaluated",
    )


def assess(seed, levels, replies, count=32):
    cases = panel(seed, levels, count)
    if set(replies) != {r["id"] for r in cases}:
        raise ValueError("Need one decision per question")
    scores = {}
    for skill in SKILLS:
        hits = sum(grade(r, replies[r["id"]]) for r in cases if r["skill"] == skill)
        level = levels[skill]
        scores[skill] = dict(
            correct=hits,
            total=count,
            level=level,
            next_level=next_level(level, hits, count),
        )
    return scores
