"""Derive independent skill, trajectory, confidence and judgment scores from private replays."""

from collections import Counter
from math import isclose

from sss import signed
from sss.records import digest
from .chat import END_TURN
from .pointer_steps import encoded, KEYS, STATES, walk
from .residual_report import require

WEIGHT = {1: (3, 3), 2: (2, 2), 3: (1, 1)}
COST = {1: (1, 3), 2: (1, 2), 3: (1, 1)}


def verify(rows, split, index, t):
    cases = encoded(split, index)
    require(len(rows) == len(cases) == 216 and t in (1, 3), "Panel coverage")
    policies = {"1"} if t == 1 else {"1", "2", "3", "4", "5", "adaptive"}
    for r, (uid, (x, mask), depth) in zip(rows, cases, strict=True):
        q = mask.index(1) - 1
        key = chr(x[q - 2])
        table = x[9:15].decode()
        oracle = walk(table, key)
        require(
            r["uid"] == uid
            and (r["table"], r["key"], r["oracle"]) == (table, key, oracle)
            and len(oracle) == depth
            and r["expected"] == [ord(oracle[-1]), END_TURN],
            "Wrong oracle or item",
        )
        require(set(r["observations"]) == policies, "Missing policy")
        for name, v in r["observations"].items():
            require(
                len(v["output"]) == len(v["logp"]) == 2
                and all(type(x) is int and 0 <= x < 128 for x in v["output"])
                and all(signed.number(x) and x <= 0 for x in v["logp"]),
                "Invalid prediction",
            )
            p = v["path"]
            if name == "adaptive":
                require(
                    1 <= len(p) <= t
                    and all(k in KEYS for k in p[:-1])
                    and p[-1] in STATES
                    and (p[-1].islower() or len(p) == t),
                    "Invalid decision",
                )
            else:
                require(p == "", "Forced depth is not a judgment")
    tables = {r["table"] for r in rows}
    require(
        len(tables) == 36 and len({(r["table"], r["key"]) for r in rows}) == 216,
        "Incomplete tables",
    )


def correct(row, mode):
    return row["observations"][mode]["output"] == row["expected"]


def hits(rows, mode):
    return {r["uid"]: correct(r, mode) for r in rows}


def change(rows, left, right):
    return signed.transition(hits(rows, left), hits(rows, right)) if rows else None


def stopping(rows):
    """Only score decisions a model actually made. Label never-reached steps separately."""
    counts = Counter()
    for r in rows:
        path = r["observations"]["adaptive"]["path"]
        oracle = r["oracle"]
        limit = path[-1].isupper()
        decision = (
            "forced"
            if limit
            else "early"
            if len(path) < len(oracle)
            else "late"
            if len(path) > len(oracle)
            else "timely"
        )
        counts[decision] += 1
        ok = correct(r, "adaptive")
        counts[decision + ("_right" if ok else "_wrong")] += 1
        if decision == "timely" and not ok:
            # Earliest visible disagreement. This does not identify a hidden cause.
            if path[:-1] != oracle[:-1]:
                counts["address_error"] += 1
            elif path[-1] != oracle[-1]:
                counts["terminal_error"] += 1
            elif r["observations"]["adaptive"]["output"][0] != r["expected"][0]:
                counts["readout_error"] += 1
            else:
                counts["delimiter_error"] += 1
        counts["complete_path"] += path == oracle
        counts["path_answer"] += path == oracle and ok
        counts["first_transition"] += path[0] == oracle[0]
        counts["missing"] += max(len(oracle) - len(path), 0)
        counts["extra"] += max(len(path) - len(oracle), 0)
        for v, w in zip(path, oracle):
            desired = "continue" if w.isupper() else "stop"
            counts[desired + "_seen"] += 1
            counts[desired + "_right"] += w.isupper() == v.isupper()
            counts["resolved"] += v == w
            if w.isupper():
                counts["address_seen"] += 1
                counts["address_right"] += w == v
    names = ("early", "late", "forced", "timely")
    out = {
        k: counts[k]
        for label in names
        for k in (label, label + "_right", label + "_wrong")
    }
    for k in (
        "address_error",
        "terminal_error",
        "readout_error",
        "delimiter_error",
        "complete_path",
        "path_answer",
        "first_transition",
        "missing",
        "extra",
        "resolved",
        "continue_seen",
        "continue_right",
        "stop_seen",
        "stop_right",
        "address_seen",
        "address_right",
    ):
        out[k] = counts[k]
    require(
        out["stop_seen"] + out["continue_seen"] + out["missing"]
        == sum(len(r["oracle"]) for r in rows),
        "Step coverage",
    )
    require(
        sum(out[k + "_error"] for k in ("address", "terminal", "readout", "delimiter"))
        == out["timely_wrong"],
        "Missing cause breakdown",
    )
    return out


def by_table(rows, mode):
    counts = Counter()
    for r in rows:
        counts[r["table"]] += correct(r, mode)
    return {k: v / 6 for k, v in sorted(counts.items())}


def allocation(rows):
    """Randomly reassign the same multiset of pass counts within each six-key table.

    Every question has the same marginal probability of receiving each slot.
    Compute the exact permutation mean without sampling possible permutations.
    """
    groups = {}
    for r in rows:
        groups.setdefault(r["table"], []).append(r)
    gaps = []
    expected = 0
    traversals = 0
    for table, group in sorted(groups.items()):
        require(
            len(group) == 6 and {r["key"] for r in group} == set(KEYS),
            "Partial diagram",
        )
        depths = Counter(len(r["observations"]["adaptive"]["path"]) for r in group)
        traversals += sum(k * n for k, n in depths.items())
        total = sum(
            mult * sum(hits(group, str(k)).values()) for k, mult in depths.items()
        )
        expected += total
        gaps.append((sum(hits(group, "adaptive").values()) - total / 6) / 6)
    return dict(
        passes=traversals, expected_correct=expected / 6, effect=signed.clustered(gaps)
    )


def baselines(rows, mode):
    # Reuse measured predictions on complete held-out tables. No extra model calls.
    by = {(r["table"], r["key"]): r["observations"][mode]["output"] for r in rows}
    tables = sorted({t for t, k in by})
    order = dict(zip(tables, tables[1:] + tables[:1], strict=True))
    n = len(rows)
    return dict(
        two_terminals=0.5,
        most_common=max(Counter(r["oracle"][-1] for r in rows).values()) / n,
        ignore_key=sum(by[r["table"], "A"] == r["expected"] for r in rows) / n,
        rotate_tables=sum(
            by[order[r["table"]], r["key"]] == r["expected"] for r in rows
        )
        / n,
        one=sum(hits(rows, "1").values()) / n,
        training_max=sum(
            hits(rows, "3" if "3" in rows[0]["observations"] else "1").values()
        )
        / n,
    )


def details(rows, mode, history):
    n = len(rows)
    predictions = [r["observations"][mode] for r in rows]
    perf = sum(correct(r, mode) for r in rows)
    probs = signed.confidence(
        [
            (sum(p["logp"]), p["top"], p["output"][0] == r["expected"][0])
            for r, p in zip(rows, predictions, strict=True)
        ],
        0.5,
    )
    events = [
        (len(r["oracle"]), "correct" if correct(r, mode) else "wrong") for r in rows
    ]
    refs = baselines(rows, mode)
    if mode == "adaptive":
        budget = allocation(rows)
        refs["random_depth"] = budget["expected_correct"] / n
    if history and history.get("prior") is not None:
        prior = history["prior"]
        refs["previous"] = (prior["retained"] + prior["lost"]) / n
    out = signed.performance(perf, n - perf, baselines=refs)
    out.update(
        confidence=probs,
        weighted=signed.utility(events, WEIGHT),
        cost=signed.utility(events, COST),
        interval=signed.clustered(by_table(rows, mode).values()),
        by_depth=[
            sum(correct(r, mode) for r in rows if len(r["oracle"]) == k)
            for k in (1, 2, 3)
        ],
    )
    if history:
        require(
            perf == history["exact"]
            and sum(
                p["output"][0] == r["expected"][0]
                for r, p in zip(rows, predictions, strict=True)
            )
            == history["first"]
            and isclose(probs["nll"] / 2, history["nll"], abs_tol=2e-5),
            "Published outcome mismatch",
        )
    if mode == "adaptive":
        z = stopping(rows)
        require(
            z["timely"] == history["on_time"]
            and z["timely_right"] == history["joint"]
            and z["early"] == history["early"]
            and z["late"] == history["late"]
            and z["forced"] == history["timeout"],
            "Changed stopping decisions",
        )
        out["judgment"] = z
        out["budget"] = budget
        out["different_from_forced"] = sum(
            p["output"] != r["observations"][str(len(p["path"]))]["output"]
            for p, r in zip(predictions, rows, strict=True)
        )
    return out


def value(rows, split, index, t, history):
    verify(rows, split, index, t)
    fixed = {"1": "one", "3": "max", "adaptive": "adaptive"}
    modes = {
        k: details(rows, k, history.get(fixed.get(k)))
        for k in sorted(rows[0]["observations"])
    }
    result = dict(policies=modes, panel=digest([r["uid"] for r in rows]))
    if t == 1:
        return result
    moves = []
    for i in range(1, 5):
        a, b = str(i), str(i + 1)
        x = by_table(rows, a)
        y = by_table(rows, b)
        rec = dict(
            start=i,
            all=change(rows, a, b),
            interval=signed.clustered([y[k] - x[k] for k in x]),
            by_depth=[
                change([r for r in rows if len(r["oracle"]) == d], a, b)
                for d in (1, 2, 3)
            ],
        )
        if i <= 3:
            # Stratify a matched fixed-depth replay by the observed adaptive choice.
            for label in ("stopped", "continue", "prior_exit"):
                subset = []
                for r in rows:
                    p = r["observations"]["adaptive"]["path"]
                    actual = (
                        "prior_exit"
                        if len(p) < i
                        else "continue"
                        if p[i - 1].isupper()
                        else "stopped"
                    )
                    if actual == label:
                        subset.append(r)
                rec[label] = change(subset, a, b)
        moves.append(rec)
    result.update(
        moves=moves,
        adaptive_vs_one=change(rows, "1", "adaptive"),
        adaptive_vs_max=change(rows, "3", "adaptive"),
    )
    return result
