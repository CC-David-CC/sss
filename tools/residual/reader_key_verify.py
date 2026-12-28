"""Validate the six frozen replays and count same-start path transitions."""

from itertools import combinations
from math import isfinite

from sss.suites.ascii_school.reader_key_rank import PLAN, POSITIONS, beats_controls, require
from .reader_compose import check_score

PANELS = ("validation", "fresh")
PROGRAMS = ("AA", "AB", "BA", "BB")
ARMS = ("value", "self_full", "self_keys", "toggled", "row_full", "row_keys",
        "wrong_full", "wrong_keys", "true", "swap")
EVENTS = {"original": "both", "strict": "path_strict"}
EDITS = ("key", "first", "second", "order", "alternative")
N = 576


def fields(record, names):
    require(type(record) is dict and set(record) == set(names), "Unexpected fields")


def counts(record, names, n=N):
    require(all(type(record[k]) is int and 0 <= record[k] <= n for k in names),
            "Invalid count")


def transition(old, new, before, after):
    """Recount an intersection without exporting either membership vector."""
    for bits, hits in ((old, before), (new, after)):
        require(type(bits) is list and len(bits) == N
                and all(type(b) is int and b in (0, 1) for b in bits)
                and sum(bits) == hits, "Changed path membership")
    kept = sum(a*b for a, b in zip(old, new, strict=True))
    return dict(kept=kept, lost=before-kept, gained=after-kept)


def check_change(change, before, after):
    fields(change, ("kept", "lost", "gained"))
    counts(change, change)
    require(change["kept"]+change["lost"] == before
            and change["kept"]+change["gained"] == after
            and before+change["gained"] <= N, "Impossible overlap")


def position(pos, row):
    numeric = ("n", "fixed", "shifted", "shifted_stopped", "row", "key_ties", "type_ties")
    margins = ("identity_margin", "type_margin")
    fields(row, (*numeric, *margins, "beats_symbol", "beats_stopped", "keys", "full", "conflict"))
    counts(row, numeric)
    require(row["n"] == N and row["fixed"] == N//12
            and row["row"] == {"self": row["row"], "row": N, "wrong": 0}[pos]
            and all(type(row[k]) in (float, int) and isfinite(row[k]) for k in margins),
            "Bad position control")
    conflict = row["conflict"]
    fields(conflict, ("n", "full", "keys"))
    counts(conflict, ("n",))
    for name in ("full", "keys"):
        response = row[name]
        fields(response, ("in_range", "correct", "exact", "stop"))
        counts(response, response)
        require(response["exact"] <= response["correct"] <= response["in_range"]
                and response["exact"] <= response["stop"]
                and response["correct"]-response["exact"] <= N-response["stop"],
                "Bad symbol and stop counts")
        h = conflict[name]
        fields(h, ("key", "destination"))
        counts(h, h)
        require(sum(h.values()) <= min(conflict["n"], response["stop"])
                and 0 <= response["exact"]-h["key"] <= N-conflict["n"], "Bad conflicts")
    full, keys = row["full"], row["keys"]
    require(keys["in_range"] == N and full["correct"] <= keys["correct"]
            and full["exact"] <= keys["exact"]
            and keys["correct"]-full["correct"] <= N-full["in_range"]
            and row["shifted_stopped"] <= row["shifted"]
            and row["shifted_stopped"]+keys["exact"] <= keys["stop"]
            and row["beats_symbol"] is beats_controls(N, keys["correct"], row["shifted"])
            and row["beats_stopped"] is beats_controls(N, keys["exact"], row["shifted_stopped"]),
            "Wrong control decision")


def arm(x):
    names = ("n", "first", "valid", "both", "exact", "stop", "strict",
             "path_strict", "follows_swap", "final_only")
    fields(x, (*names, "common", "edits"))
    counts(x, names)
    fields(x["common"], ("families", "complete", "constant", "total", "exact",
                         "distinct", "most_common", "relevant", "nuisance"))
    counts(x["common"], ("constant", "complete", "families"))
    counts(x["common"], ("total", "exact", "distinct", "most_common"), 6*N)
    fields(x["edits"], EDITS)
    check_score(x, N, False)
    require(x["n"] == N and x["path_strict"] <= x["strict"] and x["stop"] <= x["valid"]
            and x["path_strict"] <= x["both"] <= x["first"] <= x["valid"]
            and x["both"]+x["final_only"] == x["exact"]
            and x["final_only"] <= x["valid"]-x["first"]
            and x["follows_swap"]+x["exact"] <= x["stop"], "Invalid path")
    for e in x["edits"].values():
        fields(e, ("both", "flips", "path_both", "accepted", "accepted_flips"))
        counts(e, e)
        require(x["path_strict"] <= e["path_both"] <= min(e["both"], x["both"])
                and e["both"] <= e["accepted"] <= x["valid"]
                and e["accepted_flips"] <= min(e["flips"], e["accepted"]), "Bad path pair")


def program(record, first, second, masks=None):
    fields(record, ("arms", "joint", "changes"))
    arms, changes = record["arms"], record["changes"]
    fields(arms, ARMS)
    fields(record["joint"], POSITIONS)
    if masks is not None:
        fields(masks, ARMS)
    for name, item in arms.items():
        arm(item)
        if masks is not None:
            m = masks[name]
            fields(m, EVENTS)
            for event, field in EVENTS.items():
                transition(m[event], m[event], item[field], item[field])
            require(all(s <= b for s, b in zip(m["strict"], m["original"], strict=True)),
                    "Strict path lacks original")
    require(arms["value"]["first"] == first["value"]["exact"]
            and arms["true"]["first"] == arms["true"]["valid"] == N
            and arms["true"]["both"] == second["value"]["exact"]
            and arms["swap"]["first"] == 0 and arms["swap"]["valid"] == N
            and arms["swap"]["follows_swap"] == second["value"]["exact"]
            and arms["toggled"]["first"] == first["self"]["shifted_stopped"]
            and arms["toggled"]["valid"] == arms["self_keys"]["valid"], "Caller control drift")
    for pos in POSITIONS:
        ref, h = first[pos], record["joint"][pos]
        require(type(h) is list and len(h) == 16
                and all(type(v) is int and 0 <= v <= N for v in h)
                and sum(h) == N, "Invalid joint histogram")
        def hits(bits):
            return sum(v for i, v in enumerate(h) if i & bits == bits)
        require(hits(8) == ref["row"] and hits(4) == ref["keys"]["correct"]
                and hits(2) == ref["keys"]["stop"] and hits(6) == ref["keys"]["exact"]
                and hits(7) == arms[pos+"_keys"]["both"]
                and hits(3) == arms[pos+"_keys"]["exact"], "Unbound histogram")
        for mode in ("full", "keys"):
            r = arms[pos+"_"+mode]
            require(r["first"] == ref[mode]["exact"]
                    and r["valid"] <= min(ref[mode]["stop"], ref[mode]["in_range"])
                    and r["valid"] >= ref[mode]["stop"]+ref[mode]["in_range"]-N,
                    "Different first call")
    fields(changes, (a+"_to_"+b for a, b in combinations(ARMS, 2)))
    for a, b in combinations(ARMS, 2):
        change = changes[a+"_to_"+b]
        fields(change, EVENTS)
        for event, field in EVENTS.items():
            before, after = arms[a][field], arms[b][field]
            check_change(change[event], before, after)
            if masks is not None:
                matched = transition(masks[a][event], masks[b][event], before, after)
                require(matched == change[event], "Changed same-start pair")


def panel(item, expected, masks=None):
    fields(item, ("operations", "programs"))
    ops, programs = item["operations"], item["programs"]
    fields(ops, ("A", "B"))
    fields(programs, PROGRAMS)
    if masks is not None:
        fields(masks, PROGRAMS)
    for op in ops.values():
        fields(op, (*POSITIONS, "value"))
        fields(op["value"], ("symbol", "stop", "exact"))
        counts(op["value"], op["value"])
        for pos in POSITIONS:
            position(pos, op[pos])
            require(op[pos]["conflict"]["n"] == op["self"]["conflict"]["n"],
                    "Conflict census drift")
    require(sum(v["self"]["row"] for v in ops.values()) == expected["fields"]["30"]["block4"]["right"]
            and sum(v["self"]["conflict"]["n"] for v in ops.values()) == expected["selection"]["conflict"]["n"],
            "Wrong prompt or ranking")
    for name, rec in programs.items():
        program(rec, ops[name[0]], ops[name[1]], masks[name] if masks is not None else None)
    for prompt, name in (("26", "value"), ("30", "self_full")):
        old = expected["fields"][prompt]["stages"][-1]
        decoded = [v["value"] if prompt == "26" else v["self"]["full"] for v in ops.values()]
        key = "symbol" if prompt == "26" else "correct"
        require(sum(x[key] for x in decoded) == old["parts"]["symbol"]
                and all(sum(x[k] for x in decoded) == old[k] for k in ("stop", "exact")),
                "Free single call changed")
        for split, names in (("familiar", ("AA", "AB", "BB")), ("omitted", ("BA",))):
            earlier = expected["reuse"][prompt]["free"][split]
            now = [programs[p]["arms"][name] for p in names]
            for field in ("first", "valid", "both", "exact", "stop", "strict"):
                require(sum(t[field] for t in now) == earlier[field], "Free path drift")
            require(sum(t["path_strict"] for t in now) == earlier["membership"]["strict"],
                    "Free strict paths changed")
            for e in EDITS:
                for k in ("both", "flips"):
                    require(sum(t["edits"][e][k] for t in now) == earlier["edits"][e][k],
                            "Free edit changed")


def verify(report, source, masks=None):
    costs = ("setup_s", "restore_s", "replay_s")
    fields(report, ("plan", "step", "seed", "checkpoint", "parent", "model", "panels",
                    "torch", "parameters", *costs, "diagnostic_s", "peak_bytes", "elapsed", "scores"))
    cfg, old = source["design"], source["rows"][-1]
    require(report["plan"] == PLAN and report["checkpoint"] == source["sha256"]
            and all(report[k] == old[k] for k in ("step", "model"))
            and all(report[k] == cfg[k] for k in ("seed", "parent", "panels", "torch", "parameters")),
            "Wrong reader identity")
    fields(report["scores"], PANELS)
    fields(report["diagnostic_s"], PANELS)
    parts = [report[k] for k in costs]+list(report["diagnostic_s"].values())
    require(all(type(t) in (float, int) and isfinite(t) and t > 0 for t in parts)
            and sum(parts) <= report["elapsed"] < 1850
            and type(report["peak_bytes"]) is int and report["peak_bytes"] > 0, "Invalid clock")
    if masks is not None:
        fields(masks, PANELS)
    for split in PANELS:
        panel(report["scores"][split], old["scores"][split], None if masks is None else masks[split])
    return report


def across(before, after):
    """Join only the same reader, same program, same arm and same ordered census."""
    parent, child = before["report"], after["report"]
    require((parent["step"], child["step"]) == (49152, 52224)
            and parent["checkpoint"] == child["parent"]
            and all(parent[k] == child[k] for k in ("seed", "panels", "plan", "torch")),
            "Different trajectory")
    for split in PANELS:
        for name in PROGRAMS:
            for mode in ARMS:
                for event, field in EVENTS.items():
                    def cell(data):
                        bits = data["private_masks"][split][name][mode][event]
                        scores = data["report"]["scores"][split]["programs"][name]
                        return bits, scores["arms"][mode][field]
                    a, first = cell(before)
                    b, last = cell(after)
                    yield dict(seed=parent["seed"], panel=split, program=name, arm=mode,
                               event=event, before=first, after=last, **transition(a, b, first, last))
