"""Audit redacted branch receipts without importing an execution engine.

Completion records that a worker answered. Only an independent, task-specific
verifier can label an answer. This adapter never invokes a worker.
"""

from collections import Counter
import math


FIELDS = {"id", "model", "parent", "imports", "status", "access", "usage",
          "seconds", "pending", "reserved"}
USAGE = {"accepted", "requests", "cc", "input_tokens", "reused_tokens"}
STATES = {"queued", "running", "cancelled", "failed", "complete", "blocked", "unsettled"}


def require(ok):
    if not ok:
        raise ValueError("Invalid or inconsistent branch evidence")


def integer(n):
    return type(n) is int and n >= 0


def audit(trace, verdicts=None):
    """Compare verified alternatives for one task using inclusive ancestor cost.

    Use integer keys and explicit booleans for independent verdicts. Unknown
    outcomes are omitted. The common anchor is outside the trace. Sum distinct
    paid turns once even when an imported source shares a parent.
    """
    require(type(trace) is dict and trace.keys() == {"schema", "events"})
    require(trace["schema"] == "workflows.branch.v1" and type(trace["events"]) is list)
    verdicts = {} if verdicts is None else verdicts
    require(type(verdicts) is dict)
    require(all(integer(k) and k and type(v) is bool for k, v in verdicts.items()))
    rows = trace["events"]
    by_id, states, totals = {}, Counter(), Counter()
    depth, pending, switches, reserved = {0: 0}, 0, 0, 0
    for k, row in enumerate(rows, 1):
        require(type(row) is dict and row.keys() == FIELDS)
        require(integer(row["id"]) and row["id"] == k and integer(row["model"]))
        require(type(row["imports"]) is list)
        deps = [row["parent"], *row["imports"]]
        require(all(integer(i) and i < k for i in deps))
        require(0 not in row["imports"] and len(set(deps)) == len(deps))
        state, u, t = row["status"], row["usage"], row["seconds"]
        require(type(state) is str and state in STATES)
        require(row["access"] in ("read", "text", "overlay") and type(row["pending"]) is bool)
        require(t is None or integer(t) or type(t) is float and math.isfinite(t) and t >= 0)
        require(integer(row["reserved"]) and row["reserved"] > 0)
        require(type(u) is dict and (not u or u.keys() == USAGE))
        if u:
            require(all(integer(v) for v in u.values()) and u["requests"] > 0)
            require(u["reused_tokens"] <= u["input_tokens"] and u["accepted"] <= row["reserved"])
            require(state in ("complete", "cancelled", "failed") and not row["pending"])
            totals.update(u)
        if row["pending"]:
            require(state in ("running", "cancelled", "unsettled"))
        if state == "complete":
            require(u)
        if state in ("running", "unsettled") or u:
            require(all(by_id[i]["status"] == "complete" for i in deps if i))
        parent = row["parent"]
        if parent and by_id[parent]["model"] != row["model"]:
            switches += 1
        by_id[k] = row
        depth[k] = 1 + max(depth[i] for i in deps)
        states[state] += 1
        pending += int(row["pending"])
        reserved += row["reserved"]
    require(all(k in by_id and by_id[k]["status"] == "complete" for k in verdicts))

    def inclusive_cc(k):
        seen, todo = set(), [k]
        while todo:
            j = todo.pop()
            if j and j not in seen:
                seen.add(j)
                todo.extend([by_id[j]["parent"], *by_id[j]["imports"]])
        return sum(by_id[j]["usage"]["cc"] for j in seen)

    costs = {k: inclusive_cc(k) for k, passed in verdicts.items() if passed}
    best = min(costs.values(), default=None)
    winners = sorted(k for k, cost in costs.items() if cost == best)
    return dict(states=dict(states), depth=max(depth.values()), pending_receipts=pending,
                reserved=reserved, settled={k: totals[k] for k in sorted(USAGE)},
                model_switches_below_anchor=switches, checked=len(verdicts),
                verified=len(costs), rejected=len(verdicts) - len(costs),
                unchecked=states["complete"] - len(verdicts),
                verified_path_cc=costs, cheapest_verified=winners)
