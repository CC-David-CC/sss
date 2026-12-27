"""Per-request diagnosis of held-out B then A. No labels enter a reader call."""

from collections import Counter
from itertools import combinations, product
from random import Random

from sss.records import digest
from ..reader_address import topology
from ..reader_compose import KEYS, OMIT, PROGRAMS, Request, functions, solve, views
from ..reader_substeps import panels
from ..structured_teaching import PAYLOAD, STOP, encode, graph_at

ALTERNATIVES = ("AA", "AB", "BB")
ALPHABET = "ABCD"
NAMES = ("original", "key", "first", "order", "alternative", "second")
ERRORS = ("correct", "invalid", *ALTERNATIVES, "tie", "none")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def program(ops):
    return "".join(ALPHABET[o] for o in ops)


def stopped(pair):
    return (len(pair) == 2 and type(pair[0]) is int and pair[0] in range(PAYLOAD, PAYLOAD+12)
            and pair[1] == STOP)


def partition(response, goal, alternatives):
    """One event per BA request. Invalid comparison outputs never count as matches."""
    if not stopped(response):
        return "invalid"
    if response[0] == goal:
        return "correct"
    matches = [name for name in ALTERNATIVES if response[0] == alternatives[name]]
    if not matches:
        return "none"
    return matches[0] if len(matches) == 1 else "tie"


def truth(rows, key):
    maps = functions(rows)
    targets = {program(o): solve(maps, key, o) for o in PROGRAMS}
    need(all(targets[program(o)] == Request(rows, key, o).answer() for o in PROGRAMS), "Oracle mismatch")
    return dict(targets, A=maps[0][key]+PAYLOAD, B=maps[1][key]+PAYLOAD,
                constant=PAYLOAD, start=key+PAYLOAD)


def graph_valid(rows):
    """The original generator has two edge-disjoint directed Hamiltonian cycles."""
    functions(rows)
    need(len({(a, d) for a, _, d, _ in rows}) == 24, "Repeated edge")
    for r in (12, 13):
        nxt = {i: j for i, op, j, _ in rows if op == r}
        k, seen = 0, set()
        for _ in KEYS:
            seen.add(k)
            k = nxt[k]
        need(k == 0 and len(seen) == 12, "Not a full cycle")
    return topology(rows)


def new_pair(used, family, index):
    """Return a disjoint synthetic development graph and its order control."""
    for attempt in range(256):
        graph, codes = graph_at("validation", index, attempt)
        rows = encode(graph, codes).rows
        pin = graph_valid(rows)
        if pin in used:
            continue
        rev = tuple(Random(f"learned-v1/{family}/{index}").sample(rows, 24))
        need(rows != rev and graph_valid(rev) == pin and functions(rows) == functions(rev), "Order drift")
        used.add(pin)
        return rows, rev
    raise ValueError("No disjoint graph")


def used_graphs():
    from ..reader_address import screen
    return {topology(a) for d in (screen(), panels()) for rows in d.values() for a, _ in rows}


def distinguish(census):
    """Offline collision counts using only the graph, never imputing a prediction."""
    n, out = 0, Counter()
    for i, ((table, _), key) in enumerate(product(census, KEYS)):
        values = truth(table, key)
        values["shuffle"] = truth(census[(i//12+1) % len(census)][0], key)["BA"]
        n += 1
        for name, symbol in values.items():
            if name != "BA":
                out[name] += int(symbol != values["BA"])
        out["all_four"] += len({values[k] for k in (*ALTERNATIVES, "BA")}) == 4
    return {"n": n, "distinct": dict(out)}


def analyze(census, predictions):
    """predictions[table][row order][program in AA,AB,BA,BB][key] = (symbol,stop)."""
    need(len(predictions) == len(census), "Unmatched split")
    masks, raw, examples = {}, [], []
    for t, pair in enumerate(census):
        by_program = predictions[t][0]
        for key in KEYS:
            targets = truth(pair[0], key)
            targets["shuffle"] = truth(census[(t+1) % len(census)][0], key)["BA"]
            guesses = {program(o): tuple(by_program[j][key]) for j, o in enumerate(PROGRAMS)}
            others = {a: guesses[a][0] if stopped(guesses[a]) else None for a in ALTERNATIVES}
            obs, correct = guesses["BA"], targets["BA"]
            labels = (partition(obs, correct, targets), partition(obs, correct, others))
            examples.append(labels)
            raw.append((obs, correct, targets, others))
        for ops in PROGRAMS:
            for key in KEYS:
                hits, programs = [], []
                group = views(pair, key, ops)
                need(tuple(group) == NAMES, "Historical views changed")
                for name, request in group.items():
                    y = predictions[t][int(name == "order")][PROGRAMS.index(request.ops)][request.key]
                    hits.append(tuple(y) == (request.answer(), STOP))
                    programs.append(request.ops)
                group_id = (t, key, program(ops))
                masks[group_id] = dict(original=hits[0], strict=all(hits), three=all(hits[i] for i in (0, 1, 3)),
                                       crossing=ops != OMIT and OMIT in programs)
    totals = {}
    for j, name in enumerate(("oracle", "own")):
        labels = Counter(pair[j] for pair in examples)
        totals[name] = {k: labels[k] for k in ERRORS}
        need(sum(totals[name].values()) == len(census)*12, "Not a partition")
    comparisons = {}
    for j, family in enumerate(("oracle", "own")):
        for k in (ALTERNATIVES if j else (*ALTERNATIVES, "A", "B", "constant", "start", "shuffle")):
            ref = [(y, (a, b)[j][k]) for y, g, a, b in raw if (a, b)[j][k] is not None and (a, b)[j][k] != g]
            comparisons[family+"_"+k] = dict(distinct=len(ref),
                matches=sum(stopped(y) and y[0] == label for y, label in ref))
    scores = {}
    for label in ("omitted", "familiar", "noncrossing", "crossing"):
        selected = [v for (_, _, op), v in masks.items()
                    if ((op == "BA") if label == "omitted" else op != "BA" and
                        (label == "familiar" or (label == "crossing") == v["crossing"]))]
        scores[label] = dict(n=len(selected), **{k: sum(r[k] for r in selected)
                                                  for k in ("original", "strict", "three")})
    return dict(scores=scores, partition=totals, comparisons=comparisons,
                bad_stop=sum(y[1] != STOP for y, *_ in raw)), masks, examples


def transitions(left, right):
    need(bool(left) and left.keys() == right.keys(), "Different item identities")
    return {key: sum((bool(left[i]), bool(right[i])) == event for i in left)
            for key, event in zip(("retained", "lost", "gained", "neither"),
                                  ((True, True), (True, False), (False, True), (False, False)), strict=True)}


def intervention(table, key, focus, target, used, rejected):
    """Rotate three successors, preserving a single cycle and fixed value codebook."""
    before = truth(table, key)
    need(focus in ALTERNATIVES and target in (focus, "BA"), "Unregistered contrast")
    fixed = "BA" if target == focus else focus
    op = 12 + ALPHABET.index(target[1])
    middle = before[target[0]]-PAYLOAD
    if before["BA"] == before[focus]:
        rejected["collision"] += 1
        return
    if middle == key and target[0] == target[1]:
        rejected["first_edge"] += 1
        return
    trials = list(combinations([x for x in KEYS if x not in (key, middle)], 2))
    for a, b in trials:
        for vertices in ((middle, a, b), (middle, b, a)):
            rename = dict(zip(vertices, (*vertices[1:], middle), strict=True))
            edges = {s: (d, v) for s, r, d, v in table if r == op}
            new = tuple((s, r, *(edges[rename[s]] if r == op and s in rename else (d, v)))
                        for s, r, d, v in table)
            try:
                pin = graph_valid(new)
            except ValueError:
                rejected["graph"] += 1
                continue
            after = truth(new, key)
            if (pin in used or after[fixed] != before[fixed] or after[target] == before[target]
                    or after[target] == after[fixed] or any(before[k] != after[k] for k in "AB")):
                rejected["constraint"] += 1
                continue
            used.add(pin)
            return new
    rejected["no_valid_edit"] += 1


def probes(count=48):
    """All three contrasts are registered. Never select an edit from model outputs."""
    used, rows, rejected = used_graphs(), [], Counter()
    for i in range(count):
        base = new_pair(used, "interventions", 317000+i)[0]
        key = i % 12
        for focus in ALTERNATIVES:
            for target in ("BA", focus):
                alt = intervention(base, key, focus, target, used, rejected)
                if alt:
                    rows.append((i, key, focus, target, base, alt))
    return rows, dict(rejected)


def edit_scores(pairs, outputs):
    """Source predictions and edited predictions must each contain both generated tokens."""
    need(len(pairs) == len(outputs), "Missing edit")
    out = {}
    for (_, key, focus, target, a, b), (left, right) in zip(pairs, outputs, strict=True):
        block = out.setdefault(f"{focus}_move_{target}", Counter())
        u, v = truth(a, key), truth(b, key)
        block["n"] += 1
        both = stopped(left) and stopped(right)
        block["both_valid"] += both
        block["flipped"] += both and left[0] != right[0]
        block["same"] += both and left[0] == right[0]
        for name in ("BA", focus):
            block[name+"_left"] += tuple(left) == (u[name], STOP)
            block[name+"_right"] += tuple(right) == (v[name], STOP)
            block[name+"_both"] += both and (left[0], right[0]) == (u[name], v[name])
        block["to_changed"] += both and left[0] != v[target] == right[0]
    return {k: dict(v) for k, v in out.items()}
