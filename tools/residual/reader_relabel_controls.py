"""Check what an instruction-blind program can do when operation names are exchanged."""

import argparse
from functools import lru_cache
import json

from sss.suites.ascii_school.reader_compose import Request, shortcuts
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import panels
from .reader_relabel import NAMES, POLICIES, checked, choose, exchange, other, sizes

METHODS = ("solver", "constant", "identity", "first", "last", "reversed", "fixed")


def references(pairs):
    @lru_cache(maxsize=None)
    def answers(req, swap):
        item = Request(exchange(req.table), req.key, other(req.ops)) if swap else req
        out = shortcuts(item)
        require(set(out) == set(METHODS) and out["solver"] == req.answer(), "Mismatched reference")
        return out

    result = {name: {p: {m: dict(original=0, strict=0) for m in METHODS} for p in POLICIES}
              for name in NAMES}
    for _, name, group, _ in checked(pairs):
        for policy in POLICIES:
            rows = [answers(r, choose(policy, r.ops)) for r in group]
            for m in METHODS:
                counts = result[name][policy][m]
                counts["original"] += rows[0][m] == rows[0]["solver"]
                counts["strict"] += all(row[m] == row["solver"] for row in rows)
    answers.cache_clear()
    return result


def study():
    data = panels()
    for panel in ("validation", "fresh"):
        pairs = data[panel]
        groups = sizes(pairs)
        for name, by_policy in references(pairs).items():
            for policy, methods in by_policy.items():
                for method, values in methods.items():
                    yield dict(panel=panel, program=name, policy=policy, method=method,
                               n=sum(groups[name].values()), different=groups[name]["different"], **values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Emit all 224 control summaries as JSON.")
    if parser.parse_args().all:
        print(json.dumps(list(study()), sort_keys=True, allow_nan=False))
    else:
        print("Panel       BA rule       Original   Strict")
        for r in study():
            if r["program"] == "BA" and r["policy"] == "to_ab":
                print(f"{r['panel']:<12}{r['method']:<14}{r['original']:>8}{r['strict']:>9}")
