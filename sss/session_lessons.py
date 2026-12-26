"""Select causal practice examples from synthetic saved edits. Never execute text."""

import random
from .records import digest

SKILL = "code.session_lessons"
KIND = "session_lessons"
VERSION = "session-lessons-v1"
RULES = (
    "Extract training examples from this coding log. U requests a return expression. "
    "Teach an A edit only if it matches U for that file and T reports PASS for that "
    "edit ID before the next edit of that file. Ignore private lines. "
    "For each target give all earlier public IDs of its file in order, then > and "
    "the edit ID. Earlier attempts are context only. Use log order, comma-separated "
    "without spaces (example QR>B,S>D). Return - if none.\n"
)


def _text(r):
    return f"{r['id']} {r['file']} {r['role']} {r['text']}"


def generate(split, index, gate, seed):
    """Vary file identity, target, event names and interleaving independently."""
    from .foundations import Exercise

    family = f"{VERSION}-{split}-{gate}"
    trial = f"{seed}:{family}:{index}"
    rng = random.Random(digest(trial))
    start = {"practice": 10, "development": 100, "qualification": 200}[split]
    labels = iter(rng.sample("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 26))
    streams = []
    # Cover negative evidence even in a three-case diagnostic.
    modes = {
        "independent": (("ok",), ("fail",), ("wrong",), ("ok",)),
        "composition": (("ok", "ok"), ("wrong", "ok"), ("ok", "missing"), ("fail", "wrong")),
        "transfer_recovery": (("retry",), ("stale",), ("retry", "private"), ("private", "retry")),
    }[gate]
    names = rng.sample(range(10, 99), 2)
    for slot, mode in enumerate(modes[index % len(modes)]):
        stream = []
        path = f"f{names[slot]}.py"

        def add(role, text):
            label = next(labels)
            stream.append(dict(id=label, file=path, role=role, text=text))
            return label

        n = start + rng.randrange(80)
        op = rng.choice(("+", "-"))
        wanted, bad = f"x{op}{n}", f"x{op}{n + 1}"
        add("U", wanted)
        if rng.randrange(2):
            add("T", "read return x")
        if gate == "transfer_recovery":
            first = add("A", "return " + (wanted if mode == "stale" else bad))
            add("T", f"{first} FAIL")
            add("private", "prior draft")
        target = add("A", "return " + (bad if mode == "wrong" else wanted))
        if mode != "missing":
            result = "FAIL" if mode == "fail" else "PASS"
            check = first if mode == "stale" else target
            add("private" if mode == "private" else "T", f"{check} {result}")
        streams.append(stream)
    rows = []
    while streams:
        stream = rng.choice(streams)
        rows.append(stream.pop(0))
        if not stream:
            streams.remove(stream)
    prompt = RULES + "\n".join(map(_text, rows))
    return Exercise(SKILL, KIND, split, family, trial, gate, dict(events=rows), prompt)


def reference(exercise):
    """Build the answer by following the current edit of each file."""
    history, goal, pending, approved = {}, {}, {}, {}
    for i, row in enumerate(exercise.payload["events"]):
        label, path, role, text = (row[k] for k in ("id", "file", "role", "text"))
        if role == "private":
            continue
        if role == "U":
            goal[path] = "return " + text
            history[path] = ""
        elif role == "A":
            pending[path] = i, label, text, history[path]
        elif path in pending:
            pos, edit, body, prefix = pending[path]
            if text == edit + " PASS" and body == goal[path]:
                approved[pos] = prefix + ">" + edit
        history[path] += label
    return ",".join(approved[i] for i in sorted(approved)) or "-"


def _verified(rows):
    """Check each edit against its own earlier request and later evidence."""
    for i, edit in enumerate(rows):
        if edit["role"] != "A":
            continue
        past = [r for r in rows[:i] if r["file"] == edit["file"] and r["role"] != "private"]
        if not past or past[0]["role"] != "U" or edit["text"] != "return " + past[0]["text"]:
            continue
        for event in rows[i+1:]:
            if event["file"] != edit["file"]:
                continue
            if event["role"] == "A":
                break
            if event["role"] == "T" and event["text"] == edit["id"] + " PASS":
                yield past, edit
                break


def check(exercise, answer):
    """Grade the complete plan, including the causal prefix of each target."""
    if type(answer) is not str or len(answer) > 1024:
        return False
    plans = [] if answer == "-" else answer.split(",")
    expected = list(_verified(exercise.payload["events"]))
    if len(plans) != len(expected):
        return False
    for plan, (past, edit) in zip(plans, expected):
        context, sep, target = plan.partition(">")
        if not sep or target != edit["id"] or list(context) != [r["id"] for r in past]:
            return False
    return True


def practice_examples(index, gate, seed=0):
    """Return checked synthetic practice spans. Accept no external or evaluation log."""
    from .curriculum import exercise_for
    from .lesson_targets import target_segments

    case = exercise_for(SKILL, "practice", index, gate=gate, seed=seed)
    plan = reference(case)
    if not check(case, plan):
        raise ValueError("Independent session check failed")
    examples = []
    roles = {"U": ("user", "question"), "A": ("assistant", "framing"),
             "T": ("tool", "observation")}
    for past, edit in _verified(case.payload["events"]):
        spans = []
        for event in past:
            role, kind = roles[event["role"]]
            spans.append(dict(role=role, kind=kind, scope="practice", verified=False,
                              rendered=_text(event) + "\n"))
        spans.append(dict(role="assistant", kind="action", scope="practice",
                          verified=True, rendered=edit["text"]))
        mask = target_segments(spans, "actions_answer")
        if mask != [False] * len(past) + [True]:
            raise ValueError("Only the verified edit may be a target")
        examples.append(dict(source=case.identity, target_id=edit["id"], segments=spans,
                             segment_mask=mask, training_approved=False))
    return examples


def panel():
    """Fixed public development diagnostic. Sealed qualification uses its own split."""
    from .curriculum import exercise_for
    from .mastery import GATES

    return [exercise_for(SKILL, "development", i, gate=g, seed=20261225)
            for g in GATES for i in range(4)]


def report(model, outcomes, mode):
    """Keep incomplete model coverage visible. Never count it as a model error."""
    from .mastery import GATES

    rows = panel()
    if (type(model) is not str or not model.strip() or set(outcomes) != {e.identity for e in rows}
            or any(v is not None and type(v) is not bool for v in outcomes.values())):
        raise ValueError("Expected one explicit result per case and a model identity")

    def counts(group):
        values = [outcomes[e.identity] for e in group]
        return dict(planned=len(values), passed=values.count(True), failed=values.count(False),
                    unavailable=values.count(None))

    return dict(skill=SKILL, version=VERSION, split="development", model=model, mode=mode,
                panel_id=digest([e.identity for e in rows]), **counts(rows),
                gates={g: counts(e for e in rows if e.gate == g) for g in GATES},
                extract=counts(e for e in rows if reference(e) != "-"),
                abstain=counts(e for e in rows if reference(e) == "-"),
                mastery_established=False, weights_updated=False)


def score(model, replies):
    by_id = {e.identity: e for e in panel()}
    results = {}
    for row in replies:
        if (type(row) is not dict or set(row) != {"id", "answer"}
                or type(row["id"]) is not str or row["id"] not in by_id
                or row["id"] in results or type(row["answer"]) not in (str, type(None))):
            raise ValueError("Require unique known case IDs and text answers or explicit null")
        k = row["id"]
        results[k] = None if row["answer"] is None else check(by_id[k], row["answer"])
    return report(model, results, "direct-answer")


def main(argv=None):
    import argparse
    import json
    from pathlib import Path
    from .mastery import GATES

    parser = argparse.ArgumentParser(prog="sss bench session-lessons", description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    prompts = sub.add_parser("prompts", help="Export only development IDs and prompts as JSON lines")
    prompts.add_argument("--choice", action="store_true")
    sub.add_parser("practice", help="Show synthetic practice examples with segment masks")
    p = sub.add_parser("score", help="Grade one complete JSON lines response file")
    p.add_argument("--choice", action="store_true")
    p.add_argument("--model", required=True, help="Model and revision or checkpoint ID")
    p.add_argument("replies", type=Path)
    args = parser.parse_args(argv)
    if args.action == "prompts":
        cases = choices() if args.choice else [e.public() for e in panel()]
        for e in cases:
            print(json.dumps(dict(id=e["id"], prompt=e["prompt"])))
    elif args.action == "practice":
        for gate in GATES:
            for i in range(4):
                for example in practice_examples(i, gate):
                    print(json.dumps(example))
    else:
        with args.replies.open() as lines:
            grader = choice_report if args.choice else score
            result = grader(args.model, (json.loads(line) for line in lines))
        print(json.dumps(result, indent=2))
        if result["unavailable"]:
            return 2
        if result["failed"]:
            return 1
    return 0


def choices():
    """Easier development control. Swap the verdicts and reorder the receipts."""
    rows = []
    for i in range(8):
        a, b = (f"x+{110+i}", f"x-{160+i}")
        edits = [f"A  f.py return {a}", f"B  g.py return {b}"]
        if i % 2:
            edits.reverse()
        for winner in "AB":
            tests = [f"{k} {'PASS' if k == winner else 'FAIL'}" for k in "AB"]
            for order in (tests, tests[::-1]):
                prompt = "\n".join(["Which edit passed its test? Reply A or B only.",
                                    *edits, *order])
                rows.append(dict(id=digest(prompt), prompt=prompt, correct=winner))
    return rows


def choice_report(model, replies, mode="direct-answer"):
    rows = choices()
    values = {}
    for row in replies:
        if (type(row) is not dict or set(row) != {"id", "answer"}
                or type(row["id"]) is not str or row["id"] in values
                or type(row["answer"]) not in (str, type(None))):
            raise ValueError("Expected one answer per choice")
        values[row["id"]] = row["answer"]
    if not model.strip() or set(values) != {r["id"] for r in rows}:
        raise ValueError("Model identity and complete choice panel required")
    hit = [values[r["id"]] == r["correct"] for r in rows]
    pairs = sum(hit[i] and hit[i+2] for i in range(0, len(hit), 4))
    groups = sum(all(hit[i:i+4]) for i in range(0, len(hit), 4))
    missing = sum(v is None for v in values.values())
    return dict(skill=SKILL, version=VERSION+"-choice", split="development", model=model,
                mode=mode, panel_id=digest(rows), planned=len(rows), passed=sum(hit),
                failed=len(hit)-missing-sum(hit), unavailable=missing, groups=len(rows)//4,
                both_verdicts=pairs, both_orders_and_verdicts=groups,
                mastery_established=False, weights_updated=False)
