"""Test whether a frozen single-read model can identify an omitted instruction.

The selector receives only masked questions and displayed example symbols.
Only the separate grading pass has privileged labels or correct target answers.
"""

from dataclasses import dataclass
from math import fsum, isfinite

from .reader_context_cues import MASK, DEPTHS, PAYLOAD, STOP, prompt
from .structured_teaching import ASK, VALUES

SCHEMA = "sss.reader-context-choice.v1"
PINS = {
    7612: "74bc22f2ce3fc249b0582e698c6bbdf9110e4a678aac9975615624457e045f3a",
    7613: "1b28ace5d193e4e2cb8977f94cc2fe0c4d908b51f73011c8902ab147243f26d9",
    7614: "92e48688bc14e3292f3aa1cf7f869a3a2d5d143f73baef90be14a107da3d993d",
}
PANELS = ("same", "other")
MODES = (*map(str, DEPTHS), "reverse", "rotate", "missing")
VIEWS = ("u", "v", "w")


@dataclass(frozen=True)
class Observation:
    query: tuple
    examples: tuple


@dataclass(frozen=True)
class Decision:
    rule: int
    b_minus_a: float
    output: tuple


def visible(query, rule):
    if (len(query) != 99 or query[1] != MASK or query[-1] != ASK
            or type(rule) is not int or rule not in (0, 1)):
        raise ValueError("Expected hidden one-read query and rule index")
    return (query[0], 12+rule, *query[2:])


def observations(cases, mode):
    """Produce U, V, W in sequence. No target label and no hidden rule."""
    if mode not in MODES:
        raise ValueError("Unknown demonstration condition")
    count = int(mode) if mode.isdigit() else 7
    result = []
    for case in cases:
        x = prompt(case.goals[0], True)
        if not all(prompt(g, True) == x for g in case.goals):
            raise ValueError("Inconsistent final request")
        for demo in case.demos:
            shown = [(prompt(r, True), r.answer()) for r in demo[:count]]
            if mode == "reverse":
                shown.reverse()
            if mode == "rotate":
                shown = [(key, shown[(j+1) % count][1]) for j, (key, _) in enumerate(shown)]
            if mode == "missing":
                shown = [(key, None) for key, _ in shown]
            result.append(Observation(x, tuple(shown)))
    return result


def choose(inputs, scores, emit):
    """Score each observation under two fixed candidates. Ties always go to A."""
    queries, symbols, spans = [], [], []
    for item in inputs:
        start = len(queries)
        for query, symbol in item.examples:
            if symbol is None:
                continue
            if type(symbol) is not int or not PAYLOAD <= symbol < PAYLOAD+VALUES:
                raise ValueError("Invalid example answer")
            queries.extend((visible(query, 0), visible(query, 1)))
            symbols.extend((symbol, symbol))
        spans.append((start, len(queries)))
    values = scores(queries, symbols) if queries else []
    if len(values) != len(queries) or any(not isfinite(v) or v > 0 for v in values):
        raise ValueError("Missing or invalid log probabilities")
    evidence = [fsum(values[j+1]-values[j] for j in range(a, b, 2)) for a, b in spans]
    rules = [int(e > 0) for e in evidence]
    final = [visible(item.query, r) for item, r in zip(inputs, rules, strict=True)]
    outputs = emit(final)
    if len(outputs) != len(inputs) or any(len(pair) != 2 for pair in outputs):
        raise ValueError("Missing two-token response")
    return [Decision(r, s, tuple(y))
            for r, s, y in zip(rules, evidence, outputs, strict=True)]


def counts(hits):
    """Triplet and pair intersections. The two identical targets do not outvote U."""
    if not hits or any(len(h) != 3 for h in hits):
        raise ValueError("Incomplete triplets")
    return {name: sum(all(row[VIEWS.index(v)] for v in name) for row in hits)
            for name in ("u", "v", "w", "uv", "uw", "vw", "uvw")}


def grade(cases, predictions):
    if len(predictions) != 3*len(cases):
        raise ValueError("Incomplete bank")
    rules, exact, combined = [], [], []
    for i, case in enumerate(cases):
        answers = predictions[3*i:3*i+3]
        rules.append([out.rule == goal.ops[0] for goal, out in zip(case.goals, answers, strict=True)])
        exact.append([out.output == (goal.answer(), STOP)
                      for goal, out in zip(case.goals, answers, strict=True)])
        combined.append(all(rules[-1]) and all(exact[-1]))
    margins = {
        view: fsum((1 if case.goals[j].ops[0] else -1)*p.b_minus_a
                   for case, p in zip(cases, predictions[j::3], strict=True))/len(cases)
        for j, view in enumerate(VIEWS)
    }
    details = dict(margin=margins, rule=counts(rules), answer=counts(exact), both=sum(combined),
                   ties=sum(p.b_minus_a == 0 for p in predictions),
                   stopped=sum(p.output[1] == STOP for p in predictions))
    return details, [all(x) for x in exact]


def transition(before, after):
    pairs = list(zip(before, after, strict=True))
    return dict(kept=pairs.count((True, True)), gained=pairs.count((False, True)),
                lost=pairs.count((True, False)), neither=pairs.count((False, False)))
