"""Check frozen wording measurements against their training receipts and export counts."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from sss.records import digest
from sss.suites.episodic_memory.field_wording import (
    ANCHORS, FORMS, INPUTS, PANELS, VALUE_INPUTS, VERBS, VERSION,
)
from .field_report import (
    CONDITIONS, FREE, N, ORDER, SPLIT, checked, count, csv_text, groups, intersect, policy, require,
)

PARTS = (
    "get", "field_token", "field_unparsed", "practice_field", "parsed",
    "parsed_field", "identifier", "call", "early", "limit",
)
ROLES = ("first", *CONDITIONS)
TABLES = ("panels", "isolated", "changes")


def contrasts():
    """Six comparisons within verbs, six within forms and the separate schema control."""
    for verb in VERBS:
        for form in FORMS[1:]:
            yield verb + "_standard", verb + "_" + form
    for form in FORMS:
        for verb in VERBS[1:]:
            yield "read_" + form, verb + "_" + form
    yield "read_standard", "schema"


def check_parts(values):
    require(values.keys() == set(ROLES), "Missing command condition")
    for r in values.values():
        require(r.keys() == set(PARTS), "Wrong command scores")
        for k in PARTS:
            groups(r[k])
        for subset, whole in (
            ("field_token", "get"), ("field_unparsed", "field_token"),
            ("parsed_field", "parsed"), ("identifier", "parsed"),
            ("call", "field_token"),
        ):
            require(all(r[subset][k] <= r[whole][k] for k in SPLIT), "Command subsets")
        intersect(r["call"], r["parsed_field"], r["identifier"])
        items = {k: v["items"] for k, v in r.items()}
        require(items["field_unparsed"] + items["parsed"] + items["early"] <= 4 * N,
                "Conflicting parse outcomes")
        require(items["field_token"] <= items["field_unparsed"] + items["parsed"],
                "Missing prefix outcomes")
    for name, target, a, b in (
        ("hidden_id", "identifier", "text", "actor"),
        ("hidden_field", "field_token", "original", "swapped"),
    ):
        scores = values[name][target]
        require(scores[a] == scores[b] == scores["strict"] == 0 and scores["items"] <= 2 * N,
                "Hidden information was distinguishable")


def check_pair(row, left, right):
    require(row.keys() == {"both", "lost", "gained", "neither"}, "Pair categories")
    for x in row.values():
        count(x, N)
    require(sum(row.values()) == N and row["both"] + row["lost"] == left
            and row["both"] + row["gained"] == right, "Mismatched transition totals")


def check_nested(before, after, left_lost, right_lost):
    """Changing values can remove a jointly solved history only if a prompt lost it."""
    require(before - left_lost - right_lost <= after <= before,
            "Inconsistent groups across both prompts and both value assignments")


def check_panel(key, panel, previous):
    require(panel.keys() == {"free", "changed", "isolated", "across_values"}, "Panel coverage")
    left, right = panel["free"], panel["changed"]
    for session in (left, right):
        require(session.keys() == {"counts", *FREE}, "Session coverage")
        policy(session)
    require(left["first"] == right["first"], "Value edit changed first decision")
    check_parts(panel["isolated"])
    if key in ANCHORS:
        old = ANCHORS[key]
        target = previous["free"] if old == "fresh" else previous["extra"][old]
        require(left == target, "Changed enrollment reference")
    if key == "read_standard":
        for name in CONDITIONS:
            old, new = previous["second"][name], panel["isolated"][name]
            for before, after in (("call", "call"), ("id", "identifier"), ("field", "parsed_field")):
                require(old[before] == new[after], "Changed isolated reference")
    cross = panel["across_values"]
    require(cross.keys() == set(FREE), "Value contrast scores")
    for k in FREE:
        check_pair(cross[k], left[k]["strict"], right[k]["strict"])
    require(cross["first"]["lost"] == cross["first"]["gained"] == 0, "Value edit changed histories")
    return {k: cross[k]["both"] for k in FREE}


def verify(result, previous):
    panels = result["results"]
    require(panels.keys() == set(PANELS), "Incomplete question set")
    joint = {k: check_panel(k, panels[k], previous) for k in PANELS}
    names = {a + "__" + b for a, b in contrasts()}
    require(len(names) == 13, "Expected thirteen contrasts")
    for side in ("comparisons", "both_values"):
        require(result[side].keys() == names, "Missing prompt comparison")
        for a, b in contrasts():
            rows = result[side][a + "__" + b]
            require(rows.keys() == set(FREE), "Missing prompt metric")
            for k in FREE:
                left, right = (panels[p]["free"][k]["strict"] if side == "comparisons"
                               else joint[p][k] for p in (a, b))
                check_pair(rows[k], left, right)
                if side == "both_values":
                    check_nested(result["comparisons"][a + "__" + b][k]["both"], rows[k]["both"],
                                 panels[a]["across_values"][k]["lost"],
                                 panels[b]["across_values"][k]["lost"])
    return joint


def load_one(run_path, result_path, expected_hash, arch, arm):
    """Read both private files once. The export contains no run identifiers or paths."""
    raw = run_path.read_bytes()
    data = result_path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected_hash, "Frozen receipt digest changed")
    r, q = json.loads(raw), json.loads(data)
    rows = checked(r, arch, arm)
    require(r["design"]["device"] == "cuda" and not r["design"]["mini"], "Not a full endpoint")
    keys = dict(arch=arch, arm=arm, version=VERSION, mini=False, step=137288,
                model=rows[-1]["model"], parent=digest(r), checkpoint=r["checkpoint"],
                receipt=hashlib.sha256(raw).hexdigest(), inputs=INPUTS, value_inputs=VALUE_INPUTS)
    for key, expected in keys.items():
        require(q[key] == expected and type(q[key]) is type(expected), "Wrong identity of " + key)
    require(set(q) == {*keys, "eval_s", "elapsed_s", "peak", "results", "comparisons", "both_values"},
            "Expected a complete frozen run")
    require(all(re.fullmatch("[0-9a-f]{64}", q[k]) for k in ("model", "checkpoint")), "Invalid hash")
    require(0 < q["eval_s"] <= q["elapsed_s"] and math.isfinite(q["elapsed_s"])
            and type(q["peak"]) is int and q["peak"] > 0, "Missing measurement")
    return q, verify(q, rows[-1]["scores"])


def tables(sources):
    """Pair the same 32 histories across all conditions. Never pool repeated observations."""
    require(len(sources) == len(ORDER), "Need all six registered endpoints")
    output = {k: [] for k in TABLES}
    seen = set()
    for (reader, arm), (run, result, sha) in zip(ORDER, sources, strict=True):
        q, joint = load_one(Path(run), Path(result), sha, reader, arm)
        require(q["checkpoint"] not in seen, "Repeated endpoint")
        seen.add(q["checkpoint"])
        tag = dict(reader=reader, arm=arm)
        for name in PANELS:
            panel = q["results"][name]
            for k in FREE:
                row = dict(**tag, prompt=name, metric=k, histories=N,
                           original=panel["free"][k]["strict"], edited=panel["changed"][k]["strict"],
                           both=joint[name][k])
                for n in ("lost", "gained", "neither"):
                    row[n] = panel["across_values"][k][n]
                output["panels"].append(row)
            for role in ROLES:
                readings = panel["isolated"][role]
                row = dict(**tag, prompt=name, decision=role, histories=N, requests=N * 4)
                for part in PARTS:
                    row[part] = readings[part]["strict"]
                for part in PARTS:
                    row[part + "_items"] = readings[part]["items"]
                output["isolated"].append(row)
        for a, b in contrasts():
            for group_size, side in ((4, "comparisons"), (8, "both_values")):
                for k in FREE:
                    transition = q[side][a + "__" + b][k]
                    row = dict(**tag, start=a, end=b, group_size=group_size, metric=k, histories=N)
                    for n in ("both", "lost", "gained", "neither"):
                        row[n] = transition[n]
                    output["changes"].append(row)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=TABLES)
    parser.add_argument("--pair", nargs=3, action="append", required=True,
                        metavar=("RUN", "FROZEN", "FROZEN_SHA256"),
                        help="repeat once per endpoint in the registered order")
    args = parser.parse_args()
    sys.stdout.write(csv_text(tables(args.pair)[args.table]))


if __name__ == "__main__":
    main()
