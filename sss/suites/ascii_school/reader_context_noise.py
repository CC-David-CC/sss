"""Paired sensitivity to unreliable examples. No training or blind inputs."""

from dataclasses import dataclass
from math import fsum, isfinite

from .reader_compose import Request
from .reader_context_choice import DEPTHS, STOP, Decision, grade, observations, transition, visible

SCHEMA = "sss.reader-context-noise.v1"
CLEAN = {
    7612: "0384401fcfd2844bce03e22e87349960ea141c227fce625142c3001798eba9ab",
    7613: "ffe825f8efef64202b4c07dd52ed9efc580c2ad8a01feaa229ff24c83ac61503",
    7614: "f0ca40b8fdbbb71f62d448a1fcda0617633cad190d17d678dbe27fa9e64ab72f",
}
METHODS = ("sum", "vote")
CONDITIONS = ("clean", "independent", "common", "repeat")
MAX_N = 7
MASS = 5**MAX_N


@dataclass(frozen=True)
class Cache:
    # Each pair holds log p(display | B) minus log p(display | A)
    # for an unmodified and a flipped display. Never pass both to the selector.
    odds: tuple
    outputs: tuple


def masks(condition):
    """One bit per example position. Low bit comes first. Marginalize the suffix."""
    if condition == "independent":
        for mask in range(1 << MAX_N):
            yield mask, 4**(MAX_N-mask.bit_count())
    elif condition in ("common", "repeat"):
        yield 0, 4*MASS//5
        yield (1 << MAX_N)-1, MASS//5
    elif condition == "clean":
        yield 0, MASS
    else:
        raise ValueError("Unknown display policy")


def symbols(cases):
    """Change only the displayed symbol. Both possible values were screened."""
    for case in cases:
        prohibited = {q.answer() for q in case.goals}
        for goal, demo in zip(case.goals, case.demos, strict=True):
            if len(demo) != MAX_N or len(goal.ops) != 1:
                raise ValueError("Need seven matched demonstrations")
            for d in demo:
                opposite = Request(d.table, d.key, (1-goal.ops[0],))
                pair = d.answer(), opposite.answer()
                if (d.key == goal.key or d.ops != goal.ops or pair[0] == pair[1]
                        or prohibited.intersection(pair)):
                    raise ValueError("Leaking or ambiguous example")
                yield pair


def cache(cases, reader):
    """Score the alternatives separately. Greedy target generation uses no labels."""
    prompts = observations(cases, "7")
    alternatives = list(symbols(cases))
    queries = [visible(x, r) for item in prompts for x, _ in item.examples for r in (0, 1)]
    rows = []
    for index in (0, 1):
        labels = [p[index] for p in alternatives for _ in range(2)]
        scores = reader.score(queries, labels)
        if len(scores) != len(queries) or any(not isfinite(x) or x > 0 for x in scores):
            raise ValueError("Invalid log probabilities")
        rows.append([b-a for a, b in zip(scores[::2], scores[1::2], strict=True)])
    pairs = tuple(zip(*rows, strict=True))
    out = reader.emit([visible(p.query, r) for p in prompts for r in (0, 1)])
    if len(out) != 2*len(prompts) or any(len(y) != 2 for y in out):
        raise ValueError("Missing candidate answer")
    return [Cache(pairs[i*MAX_N:(i+1)*MAX_N], (tuple(out[2*i]), tuple(out[2*i+1])))
            for i in range(len(prompts))]


def select(displayed, method):
    """Only visible evidence is supplied. Zero evidence casts no vote. Ties go to A."""
    if method == "sum":
        return fsum(displayed)
    if method == "vote":
        return sum((x > 0)-(x < 0) for x in displayed)
    raise ValueError("Unknown selector")


def verify_clean(cases, saved, reference):
    """Reconstruct every earlier clean result, including signed margins and intersections."""
    if len(saved) != 3*len(cases):
        raise ValueError("Incomplete panel")
    seen = []
    for n in DEPTHS:
        decisions = []
        for entry in saved:
            score = select([p[0] for p in entry.odds[:n]], "sum")
            r = int(score > 0)
            decisions.append(Decision(r, score, entry.outputs[r]))
        row, flags = grade(cases, decisions)
        if n:
            row["previous"] = transition(seen[-1], flags)
        if n > 1:
            row["one"] = transition(seen[1], flags)
        seen.append(flags)
        original = reference[str(n)]
        if any(original[k] != value for k, value in row.items()):
            raise ValueError(f"Clean replay mismatch at {n}")


def tally(cases, saved, condition, method):
    """Accumulate integer event mass on whole U,V,W triples. No Monte Carlo."""
    if not cases or len(saved) != 3*len(cases):
        raise ValueError("Expected at least one complete triple")
    totals = [dict(exact=0, rule=0, both=0, individual=0, ties=0,
                   gained=0, lost=0, gain_from_one=0, loss_from_one=0) for _ in DEPTHS]
    for i, case in enumerate(cases):
        entries = saved[3*i:3*i+3]
        expected = [(q.answer(), STOP) for q in case.goals]
        wanted = [q.ops[0] for q in case.goals]
        for mask, weight in masks(condition):
            # The same corrupted positions are used for U,V,W, both selectors and
            # every shorter prefix. Only the mask is shared, not the answer labels.
            signs = []
            for entry in entries:
                odds = entry.odds[:1]*MAX_N if condition == "repeat" else entry.odds
                signs.append([odds[j][(mask >> j) & 1] for j in range(MAX_N)])
            previous = first = False
            for n, row in enumerate(totals):
                margins = [select(x[:n], method) for x in signs]
                rules = [int(z > 0) for z in margins]
                hits = sum(entries[t].outputs[r] == expected[t] for t, r in enumerate(rules))
                solved = hits == 3
                row["exact"] += weight*solved
                row["rule"] += weight*(rules == wanted)
                row["both"] += weight*(solved and rules == wanted)
                row["ties"] += weight*margins.count(0)
                row["individual"] += weight*hits
                if n:
                    row["gained"] += weight*(solved and not previous)
                    row["lost"] += weight*(previous and not solved)
                    if n == 1:
                        first = solved
                    row["gain_from_one"] += weight*(solved and not first)
                    row["loss_from_one"] += weight*(first and not solved)
                previous = solved
    return totals


def panel(cases, reader, reference):
    saved = cache(cases, reader)
    verify_clean(cases, saved, reference)
    results = {c: {m: tally(cases, saved, c, m) for m in METHODS} for c in CONDITIONS}
    for n, row in enumerate(results["clean"]["sum"]):
        raw = reference[str(n)]
        if (row["exact"] != raw["answer"]["uvw"]*MASS or
                row["rule"] != raw["rule"]["uvw"]*MASS or row["both"] != raw["both"]*MASS):
            raise ValueError("Zero-error control mismatch")
    return results
