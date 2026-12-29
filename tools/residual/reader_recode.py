"""Compose two stopped single calls, varying prompt choice but keeping B before A."""

from collections import Counter
from itertools import product

from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, views
from sss.suites.ascii_school.reader_key_rank import census, require
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .reader_key_verify import PROGRAMS as NAMES
from .reader_recode_limits import N, permutation

RULES = ("KV", "VV", "VK", "KK", "target_tags", "swap_tags")
EDITS = ("key", "first", "order", "alternative", "second")
EDIT_METRICS = tuple("edit_"+k for k in EDITS)
METRICS = ("valid", "first", "true", "wrong", "exact", "final_only", "both", "path_strict",
           "toggle", "kept_after_toggle", "true_strict", *EDIT_METRICS)


def prompts(rule, ops):
    """Select both prompts from instructions alone."""
    require(rule in RULES and ops in PROGRAMS, "Unknown rule or operation")
    if rule == "target_tags":
        return "".join("VK"[op] for op in ops)
    if rule == "swap_tags":
        return "".join("KV"[op] for op in ops)
    return rule


def decode(field, pair):
    """Normalize legal stopped replies to 0..11. Reject all other model outputs."""
    require(field in ("K", "V") and len(pair) == 2 and
            all(type(x) is int and 0 <= x < 32 for x in pair), "Invalid generated pair")
    key = pair[0]-(PAYLOAD if field == "V" else 0)
    return key if pair[1] == STOP and key in KEYS else None


def route(left, right, first, base):
    """A rejected reply never addresses another row. No reference argument is available."""
    key = left[first]
    if key is None:
        return None, None, None
    require(type(key) is int and key in KEYS, "Invalid handoff")
    return key, right[base+key], right[base+(key ^ 1)]


def compare(bank, rule, wire):
    req, first, base, true, wrong = wire
    x, y = prompts(rule, req.ops)
    right = bank[y]
    key, final, changed = route(bank[x], right, first, base)
    goal = req.answer()-PAYLOAD
    accepted = key is not None
    good = accepted and base+key == true
    exact = final == goal
    flip = changed == goal
    ideal = right[true] == goal
    bad = right[wrong] == goal
    require(not good or (exact == ideal and flip == bad), "Changed second call")
    return dict(valid=accepted, first=good, true=ideal, wrong=bad, exact=exact,
                final_only=exact and not good, both=good and exact,
                toggle=flip, kept_after_toggle=good and exact and flip)


def observation(records, group):
    original, *edits = [records[q] for q in group]
    hit = original["both"]
    return dict(original, path_strict=hit and all(r["both"] for r in edits),
                true_strict=original["true"] and all(r["true"] for r in edits),
                **{k: hit and r["both"] for k, r in zip(EDIT_METRICS, edits, strict=True)})


def program(pairs, ops, scored):
    hist = Counter()
    totals = {r: Counter(dict.fromkeys(METRICS, 0)) for r in RULES}
    original, strict = [], []
    for pair, key in product(pairs, KEYS):
        edits = views(pair, key, ops)
        require(tuple(edits) == ("original", *EDITS), "Changed edits")
        a, b = 0, 0
        for bit, rule in enumerate(RULES):
            result = observation(scored[rule], edits.values())
            totals[rule].update(result)
            a |= int(result["both"]) << bit
            b |= int(result["path_strict"]) << bit
        original.append(a & 1)
        strict.append(b & 1)
        hist[a, b] += 1
    summary = dict(n=N, scores={r: dict(row) for r, row in totals.items()},
                   paired=[[x, y, n] for (x, y), n in sorted(hist.items())])
    return summary, (bytes(original), bytes(strict))


def measure(pairs, keys, values):
    """Score every request. Return only aggregate data and the two private BA audit vectors."""
    from .reader_recode_checks import verify_panel

    permutation(pairs)
    singles, wires = census(pairs)
    require(len(keys) == len(values) == len(singles) == 384, "Incomplete single calls")
    bank = {p: tuple(decode(p, y) for y in ys) for p, ys in (("K", keys), ("V", values))}
    scored = {r: {w[0]: compare(bank, r, w) for w in wires} for r in RULES}
    out, bits = {}, {}
    for name, ops in zip(NAMES, PROGRAMS, strict=True):
        require(name == "".join("AB"[i] for i in ops), "Different program order")
        out[name], bits[name] = program(pairs, ops, scored)
    return verify_panel(out), bits["BA"]
