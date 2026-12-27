"""Audit a synthetic visibility contrast without reading a model or a checkpoint."""

from collections import Counter
from hashlib import sha256
import json

from sss.suites.ascii_school.reader_visibility import PROGRAMS, TABLES, cases, require, supplied


def audit():
    totals = {"".join("AB"[i] for i in ops): Counter() for ops in PROGRAMS}
    counts = {name: Counter() for name in totals}
    order = sha256()
    for table in range(TABLES):
        for group in cases(table):
            first = group.requests[0]
            name = "".join("AB"[i] for i in first.ops)
            record = totals[name]
            members = group.requests
            n = len(members)
            order.update(json.dumps([r.inputs() for r in members], separators=(",", ":")).encode()+b"\n")
            counts[name][n] += 1
            record["groups"] += 1
            record["singleton"] += int(n == 1)
            record["requests"] += n
            record["row_ceiling"] += 1
            for label, picks in (
                ("supplied", [supplied(r) for r in members]),
                ("shifted", [supplied(r, 1) for r in members]),
                ("repeat", [first.trace()[1]] * n),
            ):
                record[label] += group.score(picks)["correct"]
            require(all(r.table[supplied(r, 1)][3] != r.answer() for r in members),
                    "Shift accidentally preserved an answer")
    for name, r in totals.items():
        require(r["groups"] == TABLES*12 and r["requests"] == r["supplied"] and r["shifted"] == 0,
                "Bad input or shifted control")
        require(r["repeat"] == r["row_ceiling"], "Frozen choice disagrees")
        r["sizes"] = dict(sorted(counts[name].items()))
    return dict(input_sha256=order.hexdigest(), by_program=totals)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
