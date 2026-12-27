"""Free database conversations and isolated decisions for paired field questions."""

from collections import Counter

from sss.suites.episodic_memory.algebra import Action
from sss.suites.episodic_memory.field_practice import aggregate
from sss.suites.episodic_memory.lexicon import IDS, packed
from sss.suites.episodic_memory.second_call import classify, prefixes

from .episodic_probe import Session, flags
from .second_call_probe import decode


def flattened(bank):
    return [item for g in bank for item in g]


def grouped(bits):
    return aggregate([bits[i : i + 4] for i in range(0, len(bits), 4)])


def prefix_counts(net, bank, mode, device):
    # Greedy predictions conditioned on every correct preceding token.
    verdicts = flags(net, [packed(t, mode) for _, t in flattened(bank)], device)
    return {
        k: grouped(list(col))
        for k, col in zip(
            ("path", "calls", "answer", "first"), zip(*verdicts, strict=True), strict=True
        )
    }


def isolated(net, bank, mode, device):
    """A correct first result can be supplied, hidden or shown without a field cue."""
    queue, targets = [], []
    for group in bank:
        for i in (0, 2):
            t, u = (r for _, r in group[i : i + 2])
            pair = [prefixes(r, mode)[1] for r in (t, u)]
            x, y = (p[0] for p in pair)
            diffs = [j for j, (a, b) in enumerate(zip(x, y, strict=True)) if a != b]
            if len(diffs) != 1 or (x[diffs[0]], y[diffs[0]]) != (IDS["text"], IDS["actor"]):
                raise ValueError("More than one field cue")
            j = diffs[0]
            cue_absent = ((*x[:j], IDS["<hidden>"], *x[j + 1 :]), pair[0][1])
            for r, clean in zip((t, u), pair, strict=True):
                queue.append((clean, prefixes(r, mode, True)[1], cue_absent))
                targets.append((r.schema, r.steps[1][0]))
    unique = tuple(dict.fromkeys(q for line in queue for q in line))
    generated = decode(net, unique, device)
    report = {}
    for k, condition in enumerate(("given", "hidden_id", "hidden_field")):
        fields, ids, decisions, errors = [], [], [], Counter()
        for line, (schema, expected) in zip(queue, targets, strict=True):
            got = classify(generated[line[k]], mode, schema)
            fields.append(isinstance(got, Action) and got.op == expected.op)
            ids.append(
                isinstance(got, Action)
                and got.op in ("read", "actor", "parent", "link")
                and got.arg == expected.arg
            )
            decisions.append(got == expected)
            errors["answer_first"] += int(got == "answer")
            errors["text_for_actor"] += int(
                expected.op == "actor" and isinstance(got, Action) and got.op == "read"
            )
        report[condition] = dict(
            field=grouped(fields), id=grouped(ids), call=grouped(decisions), **errors
        )
    if report["hidden_id"]["id"]["strict"] or report["hidden_field"]["field"]["strict"]:
        raise ValueError("Distinguished identical prompts")
    return report


def interact(net, items, mode, device):
    """Use Session for the entire exchange. Nothing from the reference reaches decode."""
    result = []
    for start in range(0, len(items), 8):
        group = items[start : start + 8]
        sessions = []
        try:
            for w, t in group:
                sessions.append(Session(w, t.task, mode))
            while active := [s for s in sessions if not s.done]:
                contexts = [(tuple(s.context), s.generated) for s in active]
                generated = decode(net, tuple(dict.fromkeys(contexts)), device)
                for s, key in zip(active, contexts, strict=True):
                    tokens = generated[key]
                    if not tokens:
                        raise ValueError("Empty continuation")
                    for word in tokens:
                        if s.done:
                            raise ValueError("Generation beyond stop")
                        s.advance(word)
            for s, (_, t) in zip(sessions, group, strict=True):
                outcome = s.grade(t)
                expected = [a for a, _ in t.steps]
                outcome["first"] = int(s.actions[:1] == expected[:1])
                outcome["calls"] = int(s.actions == expected and not s.errors)
                result.append(outcome)
        finally:
            for s in sessions:
                s.memory.__exit__(None, None, None)
    return result


def free(net, bank, mode, device, *, collect=None):
    rows = interact(net, flattened(bank), mode, device)
    if collect is not None:
        collect.extend(all(r["exact"] for r in rows[j : j + 4]) for j in range(0, len(rows), 4))
    totals = Counter()
    for r in rows:
        totals.update(r)
    return dict(
        counts=dict(totals, n=len(rows)),
        **{k: grouped([r[k] for r in rows]) for k in ("exact", "first", "calls", "correct")},
    )


def outside(net, items, mode, device):
    """Retain zero-shot tasks and split the conditional ones by actual branch."""
    result = {}
    for (_, trace), row in zip(items, interact(net, items, mode, device), strict=True):
        key = trace.task.skill
        if key == "recover_actor":
            key += "_empty" if len(trace.steps) == 2 else "_nonempty"
        result.setdefault(key, Counter()).update(row, n=1)
    return {k: dict(v) for k, v in result.items()}
