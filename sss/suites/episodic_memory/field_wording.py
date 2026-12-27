"""Crossed prompt contrasts and a token-prefix score for the compact field task."""

from collections import Counter
from dataclasses import replace
from itertools import product

from .algebra import Action, Memory, render
from .field_practice import changed_groups, groups, revised
from .game import demonstrate
from .lexicon import IDS, packed, prompt, units
from .second_call import CALL, EXECUTE, classify, prefixes
from .worlds import SCHEMAS

VERBS = ("read", "show", "follow")
FORMS = ("standard", "moved", "short")
PANELS = tuple(f"{v}_{f}" for v, f in product(VERBS, FORMS)) + ("schema",)
ANCHORS = {"read_standard": "fresh", "follow_short": "wording", "schema": "schema"}
MODE = "compact"
VERSION = "sss.field-wording.v1"
VALUE_INPUTS = "e5a56c9e0427f47ec25b9d92d687fdca2638385e314512dbb8765f338aae7f08"
INPUTS = "b1f00df0fe2d7c47d4fce409ddc5ced2fe3fc3c7c584386f82d64da7ab24e246"


def check(value, reason):
    if not value:
        raise ValueError(reason)


def rewrite(w, trace, verb, form):
    check((verb in VERBS and form in FORMS and trace.schema == w.schema and w.schema in (0, 1)
           and trace.task.skill in ("follow", "follow_actor")), "Invalid field panel")
    event = trace.task.arg
    field = "text" if trace.task.skill == "follow" else "actor"
    sentence = {
        "standard": f"{verb} parent id then its {field} for event {event}",
        "moved": f"{verb} parent id for event {event} then its {field}",
        "short": f"{verb} parent of event {event} for {field}",
    }[form]
    value = "schema " + " ".join(SCHEMAS[w.schema]) + " . " + sentence + " ?"
    t = replace(trace.task, prompt=value)
    with Memory(w) as db:
        candidate = demonstrate(w, t, db)
    check(candidate == replace(trace, task=t), "Wording changed a reference decision")
    if form in FORMS[:2]:
        expected = Counter(prompt(trace.task))
        expected[IDS["read"]] -= 1
        expected[IDS[verb]] += 1
        check(Counter(prompt(t)) == expected, "Unequal words")
    check(len(packed(candidate, MODE)) == len(packed(trace, MODE)) - (2 if form == "short" else 0),
          "Changed compact length")
    return w, candidate


def bank(n=32):
    original = tuple(groups(n=n))
    out = {}
    for verb, form in product(VERBS, FORMS):
        out[f"{verb}_{form}"] = tuple(tuple(rewrite(w, t, verb, form) for w, t in group)
                                      for group in original)
    out["schema"] = tuple(groups("schema", n))
    for panel, registered in ANCHORS.items():
        check(out[panel] == tuple(groups(registered, n)), "Changed registered control")
    for panel, samples in out.items():
        for aligned, common in zip(samples, original, strict=True):
            for (w, t), (ref, u) in zip(aligned, common, strict=True):
                check(t.steps == u.steps and t.answer == u.answer and w.rows == ref.rows
                      and t.task.arg == u.task.arg, "Unmatched history")
            for i in (0, 1):
                a = prefixes(aligned[i][1], MODE)
                b = prefixes(aligned[i+2][1], MODE)
                check(a[0] == b[0] and a[1] != b[1], "Changed question or missing ID contrast")
                check(prefixes(aligned[i][1], MODE, True) == prefixes(aligned[i+2][1], MODE, True),
                      "Hidden ID leaked")
    return out


def value_bank(original):
    """Change content and actor independently of both IDs and the question."""
    check(tuple(original) == PANELS, "Wrong question order")
    new = {}
    for key, groups_ in original.items():
        records = []
        for group in groups_:
            other = tuple(revised(w, t) for w, t in group)
            for (_, old), (_, now) in zip(group, other, strict=True):
                check(prefixes(old, MODE) == prefixes(now, MODE) and old.answer != now.answer,
                      "Value edit changed a command or left an answer fixed")
            for panel in (group, other):
                check(panel[0][0] == panel[1][0] and panel[2][0] == panel[3][0],
                      "Questions refer to different histories")
                for (_, a), (_, b) in zip(panel[:2], panel[2:], strict=True):
                    check(a.answer == b.answer and a.steps[1][0].arg != b.steps[1][0].arg,
                          "ID change modified the answer")
            records.append(other)
        new[key] = tuple(records)
    # Recover the registered two fields x two values panel on the unrenamed records.
    previous = tuple(a[:2]+b[:2] for a, b in zip(original["read_standard"], new["read_standard"], strict=True))
    check(previous == tuple(changed_groups(len(previous))), "Different value control")
    return new


def markers(trace, index, schema):
    action = trace.steps[index][0]
    body = units(render(action, MODE, schema))
    check(len(body) == 4 and body[0] == IDS["GET"] and body[2] == IDS["ID"], "Noncompact action")
    return CALL, *body, EXECUTE


def inspect(trace, index, tokens):
    """Check the literal generated field before demanding a parseable ID and terminator."""
    check(index in (0, 1), "Invalid call")
    expected = trace.steps[index][0]
    correct = markers(trace, index, trace.schema)
    got = classify(tokens, MODE, trace.schema)
    parsed = isinstance(got, Action)
    field = tuple(tokens[:3]) == correct[:3]
    call = got == expected
    parsed_field = parsed and got.op == expected.op
    check(not call or field and parsed_field, "Inconsistent parse")
    return {
        "get": tuple(tokens[:2]) == correct[:2],
        "field_token": field,
        "field_unparsed": field and not parsed,
        "practice_field": any(tuple(tokens[:3]) == markers(trace, index, j)[:3] for j in (0, 1)),
        "parsed": parsed,
        "parsed_field": parsed_field,
        "identifier": parsed and got.op in ("read", "actor", "link", "parent") and got.arg == expected.arg,
        "call": call,
        "early": got == "answer",
        "limit": got == "limit",
    }
